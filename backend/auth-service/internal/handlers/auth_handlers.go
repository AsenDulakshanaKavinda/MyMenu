package handlers

import (
	"auth-service/internal/emails"
	"auth-service/internal/models"
	"auth-service/internal/passwords"
	"auth-service/internal/repositories"
	"auth-service/internal/requests"
	"auth-service/internal/responses"
	"auth-service/internal/tokens"

	"crypto/rsa"
	"crypto/sha256"
	"errors"
	"fmt"
	"net/http"
	"strings"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/google/uuid"
)

type AuthConfig struct {
	Issuer          string
	PrivateKey      *rsa.PrivateKey
	AccessTokenTTL  time.Duration
	RefreshTokenTTL time.Duration
}

type AuthHandler struct {
	ur  repositories.UserRepository
	ev  repositories.EmailVerificationRepository
	pr  repositories.PasswordResetRepository
	sr  repositories.RefreshTokenRepository
	es  emails.EmailService
	cfg AuthConfig
}

func NewAuthHandler(
	ur repositories.UserRepository,
	ev repositories.EmailVerificationRepository,
	pr repositories.PasswordResetRepository,
	sr repositories.RefreshTokenRepository,
	es emails.EmailService,
	cfg AuthConfig,
) *AuthHandler {
	return &AuthHandler{
		ur:  ur,
		ev:  ev,
		pr:  pr,
		sr:  sr,
		es:  es,
		cfg: cfg,
	}
}

// ---------------------------------------------------------
// REGISTER
// ---------------------------------------------------------

func (h *AuthHandler) Register(c *gin.Context) {
	var req requests.RegisterRequest

	if err := c.ShouldBindJSON(&req); err != nil {
		responses.Error(c, http.StatusBadRequest, "Invalid registration details", err)
		return
	}

	req.Name = strings.TrimSpace(req.Name)
	req.Email = strings.ToLower(strings.TrimSpace(req.Email))

	if req.Name == "" || req.Email == "" {
		responses.Error(c, http.StatusBadRequest, "Name and email are required", nil)
		return
	}

	if len([]byte(req.Password)) > 72 {
		responses.Error(c, http.StatusBadRequest, "Password must not exceed 72 bytes", nil)
		return
	}

	passwordHash, err := passwords.HashPassword(req.Password)
	if err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to process password", err)
		return
	}

	userID := uuid.New()

	user := &models.User{
		ID:           userID,
		Email:        req.Email,
		Name:         req.Name,
		PasswordHash: passwordHash,
		Status:       models.UserStatusPending,
		Role:         models.UserRoleEmployee,
		Groups:       "",
	}

	if err := h.ur.Create(c.Request.Context(), user); err != nil {
		responses.Error(c, http.StatusConflict, "Unable to register user", err)
		return
	}

	rawToken, tokenHash, err := tokens.GenerateVerificationToken()
	if err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to generate verification token", err)
		return
	}

	verification := &models.EmailVerification{
		ID:        uuid.New(),
		UserID:    userID,
		TokenHash: tokenHash,
		ExpiresAt: time.Now().UTC().Add(15 * time.Minute),
	}

	if err := h.ev.Create(c.Request.Context(), verification); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to create verification record", err)
		return
	}

	payload := emails.SendEmailRequest{
		Receiver: user.Email,
		Subject:  "Verify your email address",
		Body: fmt.Sprintf(
			"Verify your email:\nhttp://localhost:8070/api/v1/auth/email/verify?token=%s",
			rawToken,
		),
	}

	if err := h.es.SendEmail(c.Request.Context(), payload); err != nil {
		// The user and verification record already exist.
		// A background retry/outbox is preferable in production.
		responses.Error(c, http.StatusInternalServerError, "User registered, but verification email could not be sent", err)
		return
	}

	responses.Success(
		c,
		http.StatusCreated,
		"Registration successful. Please verify your email.",
		gin.H{
			"user_id": user.ID,
			"email":   user.Email,
			"status":  user.Status,
		},
	)
}

// ---------------------------------------------------------
// LOGIN
// ---------------------------------------------------------

func (h *AuthHandler) Login(c *gin.Context) {
	var req requests.LoginRequest

	if err := c.ShouldBindJSON(&req); err != nil {
		responses.Error(c, http.StatusBadRequest, "Invalid login details", err)
		return
	}

	req.Email = strings.ToLower(strings.TrimSpace(req.Email))

	user, err := h.ur.FindByEmail(c.Request.Context(), req.Email)
	if err != nil || user == nil {
		responses.Error(c, http.StatusUnauthorized, "Invalid email or password", nil)
		return
	}

	if !passwords.CheckPasswordHash(req.Password, user.PasswordHash) {
		responses.Error(c, http.StatusUnauthorized, "Invalid email or password", nil)
		return
	}

	if user.Status != models.UserStatusActive {
		responses.Error(c, http.StatusForbidden, "Account is not active", nil)
		return
	}

	if user.EmailVerifiedAt == nil {
		responses.Error(c, http.StatusForbidden, "Please verify your email first", nil)
		return
	}

	accessToken, err := tokens.GenerateAuthToken(
		user.ID.String(),
		string(user.Role),
		"",
		h.cfg.Issuer,
		h.cfg.PrivateKey,
		h.cfg.AccessTokenTTL,
	)
	if err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to generate access token", err)
		return
	}

	refreshID := uuid.New()

	refreshToken, err := tokens.GenerateRefreshToken(
		refreshID.String(),
		user.ID.String(),
		h.cfg.Issuer,
		h.cfg.RefreshTokenTTL,
	)
	if err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to generate refresh token", err)
		return
	}

	refreshHash := sha256.Sum256([]byte(refreshToken))

	now := time.Now().UTC()
	familyID := uuid.New()

	session := &models.RefreshToken{
		ID:        refreshID,
		UserID:    user.ID,
		FamilyID:  familyID,
		TokenHash: refreshHash[:],
		ExpiresAt: now.Add(h.cfg.RefreshTokenTTL),
		CreatedAt: now,
	}

	if err := h.sr.Create(c.Request.Context(), session); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to create session", err)
		return
	}

	responses.Success(c, http.StatusOK, "Login successful", gin.H{
		"access_token":  accessToken,
		"refresh_token": refreshToken,
		"token_type":    "Bearer",
		"expires_in":    int(h.cfg.AccessTokenTTL.Seconds()),
		"user": gin.H{
			"id":    user.ID,
			"name":  user.Name,
			"email": user.Email,
			"role":  user.Role,
		},
	})
}

// ---------------------------------------------------------
// VERIFY EMAIL
// ---------------------------------------------------------

func (h *AuthHandler) VerifyEmail(c *gin.Context) {
	rawToken := strings.TrimSpace(c.Query("token"))

	if rawToken == "" {
		responses.Error(c, http.StatusBadRequest, "Verification token is required", nil)
		return
	}

	hash := sha256.Sum256([]byte(rawToken))

	verification, err := h.ev.FindByHash(c.Request.Context(), hash[:])
	if err != nil || verification == nil {
		responses.Error(c, http.StatusBadRequest, "Invalid verification token", nil)
		return
	}

	now := time.Now().UTC()

	if verification.UsedAt != nil || verification.RevokedAt != nil || !verification.ExpiresAt.After(now) {
		responses.Error(c, http.StatusBadRequest, "Verification token is expired or already used", nil)
		return
	}

	if err := h.ur.UpdateEmailVerified(c.Request.Context(), verification.UserID); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to verify email", err)
		return
	}

	if err := h.ur.UpdateStatus(c.Request.Context(), verification.UserID, models.UserStatusActive); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to activate account", err)
		return
	}

	if err := h.ev.MarkAsUsed(c.Request.Context(), verification.ID); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to complete verification", err)
		return
	}

	responses.Success(c, http.StatusOK, "Email verified successfully", nil)
}

// ---------------------------------------------------------
// RESEND EMAIL VERIFICATION
// ---------------------------------------------------------

func (h *AuthHandler) ResendVerification(c *gin.Context) {
	var req requests.ResendVerificationRequest

	if err := c.ShouldBindJSON(&req); err != nil {
		responses.Error(c, http.StatusBadRequest, "Invalid request", err)
		return
	}

	email := strings.ToLower(strings.TrimSpace(req.Email))

	user, err := h.ur.FindByEmail(c.Request.Context(), email)
	if err != nil || user == nil {
		responses.Success(c, http.StatusOK, "If the account requires verification, an email will be sent", nil)
		return
	}

	if user.EmailVerifiedAt != nil {
		responses.Success(c, http.StatusOK, "If the account requires verification, an email will be sent", nil)
		return
	}

	rawToken, tokenHash, err := tokens.GenerateVerificationToken()
	if err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to generate verification token", err)
		return
	}

	verification := &models.EmailVerification{
		ID:        uuid.New(),
		UserID:    user.ID,
		TokenHash: tokenHash,
		ExpiresAt: time.Now().UTC().Add(15 * time.Minute),
	}

	if err := h.ev.Create(c.Request.Context(), verification); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to create verification record", err)
		return
	}

	payload := emails.SendEmailRequest{
		Receiver: user.Email,
		Subject:  "Verify your email address",
		Body: fmt.Sprintf(
			"Verify your email:\nhttp://localhost:8070/api/v1/auth/email/verify?token=%s",
			rawToken,
		),
	}

	if err := h.es.SendEmail(c.Request.Context(), payload); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to send verification email", err)
		return
	}

	responses.Success(c, http.StatusOK, "Verification email sent", nil)
}

// ---------------------------------------------------------
// REFRESH ACCESS TOKEN
// ---------------------------------------------------------

func (h *AuthHandler) Refresh(c *gin.Context) {
	var req requests.RefreshTokenRequest

	if err := c.ShouldBindJSON(&req); err != nil {
		responses.Error(c, http.StatusBadRequest, "Refresh token is required", err)
		return
	}

	claims, err := tokens.ValidateRefreshToken(req.RefreshToken, h.cfg.Issuer)
	if err != nil {
		responses.Error(c, http.StatusUnauthorized, "Invalid refresh token", nil)
		return
	}

	hash := sha256.Sum256([]byte(req.RefreshToken))

	oldSession, err := h.sr.FindByRefreshTokenHash(c.Request.Context(), hash[:])
	if err != nil || oldSession == nil {
		responses.Error(c, http.StatusUnauthorized, "Refresh session not found", nil)
		return
	}

	now := time.Now().UTC()

	if oldSession.RevokedAt != nil || !oldSession.ExpiresAt.After(now) {
		responses.Error(c, http.StatusUnauthorized, "Refresh session expired or revoked", nil)
		return
	}

	if oldSession.ID.String() != claims.ID || oldSession.UserID.String() != claims.Subject {
		responses.Error(c, http.StatusUnauthorized, "Refresh token does not match session", nil)
		return
	}

	user, err := h.ur.FindByID(c.Request.Context(), oldSession.UserID)
	if err != nil || user == nil || user.Status != models.UserStatusActive {
		responses.Error(c, http.StatusUnauthorized, "User account is unavailable", nil)
		return
	}

	newRefreshID := uuid.New()

	newRefreshToken, err := tokens.GenerateRefreshToken(
		newRefreshID.String(),
		user.ID.String(),
		h.cfg.Issuer,
		h.cfg.RefreshTokenTTL,
	)
	if err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to generate refresh token", err)
		return
	}

	newHash := sha256.Sum256([]byte(newRefreshToken))

	newSession := &models.RefreshToken{
		ID:        newRefreshID,
		UserID:    user.ID,
		FamilyID:  oldSession.FamilyID,
		TokenHash: newHash[:],
		ExpiresAt: now.Add(h.cfg.RefreshTokenTTL),
		CreatedAt: now,
	}

	// IMPORTANT:
	// This operation must atomically revoke the old token,
	// link it to the replacement, and insert the new token.
	// Do not implement this as independent repository calls.
	if err := h.sr.Rotate(c.Request.Context(), oldSession.ID, newSession); err != nil {
		responses.Error(c, http.StatusUnauthorized, "Unable to rotate refresh token", nil)
		return
	}

	accessToken, err := tokens.GenerateAuthToken(
		user.ID.String(),
		string(user.Role),
		"",
		h.cfg.Issuer,
		h.cfg.PrivateKey,
		h.cfg.AccessTokenTTL,
	)
	if err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to generate access token", err)
		return
	}

	responses.Success(c, http.StatusOK, "Token refreshed successfully", gin.H{
		"access_token":  accessToken,
		"refresh_token": newRefreshToken,
		"token_type":    "Bearer",
		"expires_in":    int(h.cfg.AccessTokenTTL.Seconds()),
	})
}

// ---------------------------------------------------------
// LOGOUT
// ---------------------------------------------------------

func (h *AuthHandler) Logout(c *gin.Context) {
	var req requests.RefreshTokenRequest

	if err := c.ShouldBindJSON(&req); err != nil {
		responses.Error(c, http.StatusBadRequest, "Refresh token is required", err)
		return
	}

	claims, err := tokens.ValidateRefreshToken(req.RefreshToken, h.cfg.Issuer)
	if err != nil {
		responses.Error(c, http.StatusUnauthorized, "Invalid refresh token", nil)
		return
	}

	hash := sha256.Sum256([]byte(req.RefreshToken))

	session, err := h.sr.FindByRefreshTokenHash(c.Request.Context(), hash[:])
	if err != nil || session == nil || session.ID.String() != claims.ID {
		responses.Error(c, http.StatusUnauthorized, "Session not found", nil)
		return
	}

	if err := h.sr.Revoke(c.Request.Context(), session.ID); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to revoke session", err)
		return
	}

	responses.Success(c, http.StatusOK, "Logged out successfully", nil)
}

// ---------------------------------------------------------
// LOGOUT ALL SESSIONS
// ---------------------------------------------------------

func (h *AuthHandler) LogoutAll(c *gin.Context) {
	userID, err := authenticatedUserID(c)
	if err != nil {
		responses.Error(c, http.StatusUnauthorized, "Unauthorized", nil)
		return
	}

	if err := h.sr.RevokeAllByUserID(c.Request.Context(), userID); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to revoke sessions", err)
		return
	}

	responses.Success(c, http.StatusOK, "All sessions revoked successfully", nil)
}

// ---------------------------------------------------------
// FORGOT PASSWORD
// ---------------------------------------------------------

func (h *AuthHandler) ForgotPassword(c *gin.Context) {
	var req requests.ForgotPasswordRequest

	if err := c.ShouldBindJSON(&req); err != nil {
		responses.Error(c, http.StatusBadRequest, "Invalid request", err)
		return
	}

	email := strings.ToLower(strings.TrimSpace(req.Email))

	user, err := h.ur.FindByEmail(c.Request.Context(), email)

	// Do not disclose whether an email address is registered.
	if err != nil || user == nil {
		responses.Success(c, http.StatusOK, "If the account exists, a password reset email will be sent", nil)
		return
	}

	rawToken, tokenHash, err := tokens.GenerateVerificationToken()
	if err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to generate reset token", err)
		return
	}

	reset := &models.PasswordReset{
		ID:        uuid.New(),
		UserID:    user.ID,
		TokenHash: tokenHash,
		ExpiresAt: time.Now().UTC().Add(15 * time.Minute),
	}

	if err := h.pr.Create(c.Request.Context(), reset); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to create password reset record", err)
		return
	}

	payload := emails.SendEmailRequest{
		Receiver: user.Email,
		Subject:  "Reset your password",
		Body: fmt.Sprintf(
			"Reset your password using this token:\n%s",
			rawToken,
		),
	}

	if err := h.es.SendEmail(c.Request.Context(), payload); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to send password reset email", err)
		return
	}

	responses.Success(c, http.StatusOK, "If the account exists, a password reset email will be sent", nil)
}

// ---------------------------------------------------------
// RESET PASSWORD
// ---------------------------------------------------------

func (h *AuthHandler) ResetPassword(c *gin.Context) {
	var req requests.ResetPasswordRequest

	if err := c.ShouldBindJSON(&req); err != nil {
		responses.Error(c, http.StatusBadRequest, "Invalid request", err)
		return
	}

	if req.NewPassword != req.ConfirmPassword {
		responses.Error(c, http.StatusBadRequest, "Passwords do not match", nil)
		return
	}

	if len([]byte(req.NewPassword)) > 72 {
		responses.Error(c, http.StatusBadRequest, "Password must not exceed 72 bytes", nil)
		return
	}

	hash := sha256.Sum256([]byte(req.Token))

	reset, err := h.pr.FindByHash(c.Request.Context(), hash[:])
	if err != nil || reset == nil {
		responses.Error(c, http.StatusBadRequest, "Invalid password reset token", nil)
		return
	}

	now := time.Now().UTC()

	if reset.UsedAt != nil || reset.RevokedAt != nil || !reset.ExpiresAt.After(now) {
		responses.Error(c, http.StatusBadRequest, "Password reset token is expired or already used", nil)
		return
	}

	passwordHash, err := passwords.HashPassword(req.NewPassword)
	if err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to process password", err)
		return
	}

	if err := h.ur.UpdatePassword(c.Request.Context(), reset.UserID, passwordHash); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to update password", err)
		return
	}

	if err := h.pr.MarkAsUsed(c.Request.Context(), reset.ID); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to complete password reset", err)
		return
	}

	// Revoke all existing refresh sessions after a password reset.
	if err := h.sr.RevokeAllByUserID(c.Request.Context(), reset.UserID); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Password changed, but session revocation failed", err)
		return
	}

	responses.Success(c, http.StatusOK, "Password reset successfully", nil)
}

// ---------------------------------------------------------
// CHANGE PASSWORD
// ---------------------------------------------------------

func (h *AuthHandler) ChangePassword(c *gin.Context) {
	var req requests.ChangePasswordRequest

	if err := c.ShouldBindJSON(&req); err != nil {
		responses.Error(c, http.StatusBadRequest, "Invalid request", err)
		return
	}

	if req.NewPassword != req.ConfirmPassword {
		responses.Error(c, http.StatusBadRequest, "Passwords do not match", nil)
		return
	}

	if len([]byte(req.NewPassword)) > 72 {
		responses.Error(c, http.StatusBadRequest, "Password must not exceed 72 bytes", nil)
		return
	}

	userID, err := authenticatedUserID(c)
	if err != nil {
		responses.Error(c, http.StatusUnauthorized, "Unauthorized", nil)
		return
	}

	user, err := h.ur.FindByID(c.Request.Context(), userID)
	if err != nil || user == nil {
		responses.Error(c, http.StatusNotFound, "User not found", nil)
		return
	}

	if !passwords.CheckPasswordHash(req.CurrentPassword, user.PasswordHash) {
		responses.Error(c, http.StatusUnauthorized, "Current password is incorrect", nil)
		return
	}

	newHash, err := passwords.HashPassword(req.NewPassword)
	if err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to process password", err)
		return
	}

	if err := h.ur.UpdatePassword(c.Request.Context(), userID, newHash); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Unable to update password", err)
		return
	}

	if err := h.sr.RevokeAllByUserID(c.Request.Context(), userID); err != nil {
		responses.Error(c, http.StatusInternalServerError, "Password changed, but session revocation failed", err)
		return
	}

	responses.Success(c, http.StatusOK, "Password changed successfully. Please log in again.", nil)
}

// ---------------------------------------------------------
// GET CURRENT USER
// ---------------------------------------------------------

func (h *AuthHandler) GetCurrentUser(c *gin.Context) {
	userID, err := authenticatedUserID(c)
	if err != nil {
		responses.Error(c, http.StatusUnauthorized, "Unauthorized", nil)
		return
	}

	user, err := h.ur.FindByID(c.Request.Context(), userID)
	if err != nil || user == nil {
		responses.Error(c, http.StatusNotFound, "User not found", nil)
		return
	}

	responses.Success(c, http.StatusOK, "User retrieved successfully", gin.H{
		"id":                user.ID,
		"name":              user.Name,
		"email":             user.Email,
		"email_verified_at": user.EmailVerifiedAt,
		"status":            user.Status,
		"role":              user.Role,
		"groups":            user.Groups,
		"organization":      user.Organization,
		"title":             user.Title,
		"location":          user.Location,
		"created_at":        user.CreatedAt,
		"updated_at":        user.UpdatedAt,
	})
}

// ---------------------------------------------------------
// HELPERS
// ---------------------------------------------------------

func authenticatedUserID(c *gin.Context) (uuid.UUID, error) {
	value, exists := c.Get("user_id")
	if !exists {
		return uuid.Nil, errors.New("user_id missing from request context")
	}

	idString, ok := value.(string)
	if !ok {
		return uuid.Nil, errors.New("invalid user_id context value")
	}

	return uuid.Parse(idString)
}
