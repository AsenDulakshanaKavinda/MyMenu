package handlers

import (
	"context"
	"net/http"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/google/uuid"

	"auth-service/internal/models"
	"auth-service/internal/responses"
)

// UserHandlerRepository defines the database operations
// required by UserHandler.
type UserHandlerRepository interface {
	Create(ctx context.Context, u *models.User) error
    FindByID(ctx context.Context, userID uuid.UUID) (*models.User, error)
	FindByEmail(ctx context.Context, email string) (*models.User, error) 
	UpdateEmailVerified(ctx context.Context, id uuid.UUID) error
	UpdatePassword(ctx context.Context, id uuid.UUID, passwordHash string) error
    List(ctx context.Context, limit, offset int) ([]models.User, int64, error)
	UpdateProfile(ctx context.Context, u *models.User) error
    Update(ctx context.Context, user *models.User) error

    UpdateStatus(ctx context.Context, userID uuid.UUID, status models.UserStatus) error

    UpdateRole(ctx context.Context, userID uuid.UUID, role models.UserRole) error

    Delete(ctx context.Context, userID uuid.UUID) error
}

type UserHandler struct {
	ur UserHandlerRepository
}

func NewUserHandler(ur UserHandlerRepository) *UserHandler {
	return &UserHandler{
		ur: ur,
	}
}

// Request DTOs

type UpdateUserRequest struct {
	Name         *string `json:"name"`
	Organization *string `json:"organization"`
	Title        *string `json:"title"`
	Location     *string `json:"location"`
}

type UpdateUserStatusRequest struct {
	Status string `json:"status" binding:"required"`
}

type UpdateUserRoleRequest struct {
	Role string `json:"role" binding:"required"`
}

// GetUser retrieves a user.
// An ordinary user can only retrieve their own profile.
// An admin can retrieve any user's profile.

func (h *UserHandler) GetUser(c *gin.Context) {
	targetID, ok := parseUserID(c)
	if !ok {
		return
	}

	if !canAccessUser(c, targetID) {
		responses.Error(
			c,
			http.StatusForbidden,
			"You cannot access this user's information",
			nil,
		)
		return
	}

	user, err := h.ur.FindByID(c.Request.Context(), targetID)
	if err != nil {
		responses.Error(
			c,
			http.StatusInternalServerError,
			"Failed to retrieve user",
			err,
		)
		return
	}

	if user == nil {
		responses.Error(
			c,
			http.StatusNotFound,
			"User not found",
			nil,
		)
		return
	}

	responses.Success(
		c,
		http.StatusOK,
		"User retrieved successfully",
		user,
	)
}

// UpdateUser updates profile information.
// Users can update their own profile.
// Admins can update any user's profile.

func (h *UserHandler) UpdateUser(c *gin.Context) {
	targetID, ok := parseUserID(c)
	if !ok {
		return
	}

	if !canAccessUser(c, targetID) {
		responses.Error(
			c,
			http.StatusForbidden,
			"You cannot update this user's profile",
			nil,
		)
		return
	}

	var req UpdateUserRequest

	if err := c.ShouldBindJSON(&req); err != nil {
		responses.Error(
			c,
			http.StatusBadRequest,
			"Invalid request body",
			err,
		)
		return
	}

	// At least one field must be provided.
	if req.Name == nil &&
		req.Organization == nil &&
		req.Title == nil &&
		req.Location == nil {
		responses.Error(
			c,
			http.StatusBadRequest,
			"At least one field must be provided",
			nil,
		)
		return
	}

	user, err := h.ur.FindByID(c.Request.Context(), targetID)
	if err != nil {
		responses.Error(
			c,
			http.StatusInternalServerError,
			"Failed to retrieve user",
			err,
		)
		return
	}

	if user == nil {
		responses.Error(
			c,
			http.StatusNotFound,
			"User not found",
			nil,
		)
		return
	}

	if req.Name != nil {
		name := strings.TrimSpace(*req.Name)
		if name == "" || len(name) > 150 {
			responses.Error(
				c,
				http.StatusBadRequest,
				"Name must contain between 1 and 150 characters",
				nil,
			)
			return
		}
		user.Name = name
	}

	if req.Organization != nil {
		user.Organization = cleanOptionalString(req.Organization)
	}

	if req.Title != nil {
		user.Title = cleanOptionalString(req.Title)
	}

	if req.Location != nil {
		user.Location = cleanOptionalString(req.Location)
	}

	if err := h.ur.UpdateProfile(c.Request.Context(), user); err != nil {
		responses.Error(
			c,
			http.StatusInternalServerError,
			"Failed to update user profile",
			err,
		)
		return
	}

	// Retrieve updated record.
	updatedUser, err := h.ur.FindByID(c.Request.Context(), targetID)
	if err != nil {
		responses.Error(
			c,
			http.StatusInternalServerError,
			"Profile updated but failed to retrieve it",
			err,
		)
		return
	}

	responses.Success(
		c,
		http.StatusOK,
		"User profile updated successfully",
		updatedUser,
	)
}

// ListUsers returns a paginated list of users.
// Admin access is enforced by RequireRole middleware.

func (h *UserHandler) ListUsers(c *gin.Context) {
	limit := 20
	offset := 0

	if value := c.Query("limit"); value != "" {
		parsed, err := strconv.Atoi(value)
		if err != nil || parsed < 1 || parsed > 100 {
			responses.Error(
				c,
				http.StatusBadRequest,
				"Limit must be between 1 and 100",
				nil,
			)
			return
		}
		limit = parsed
	}

	if value := c.Query("offset"); value != "" {
		parsed, err := strconv.Atoi(value)
		if err != nil || parsed < 0 {
			responses.Error(
				c,
				http.StatusBadRequest,
				"Offset must be zero or greater",
				nil,
			)
			return
		}
		offset = parsed
	}

	users, total, err := h.ur.List(c.Request.Context(), limit, offset)
	if err != nil {
		responses.Error(
			c,
			http.StatusInternalServerError,
			"Failed to retrieve users",
			err,
		)
		return
	}

	responses.Success(
		c,
		http.StatusOK,
		"Users retrieved successfully",
		gin.H{
			"users": users,
			"pagination": gin.H{
				"limit":  limit,
				"offset": offset,
				"total":  total,
			},
		},
	)
}

// UpdateUserStatus changes a user's account status.
// Admin only.

func (h *UserHandler) UpdateUserStatus(c *gin.Context) {
	targetID, ok := parseUserID(c)
	if !ok {
		return
	}

	var req UpdateUserStatusRequest

	if err := c.ShouldBindJSON(&req); err != nil {
		responses.Error(
			c,
			http.StatusBadRequest,
			"Invalid request body",
			err,
		)
		return
	}

	status := models.UserStatus(req.Status)

	switch status {
	case "pending", "active", "disabled":
		// Valid status.
	default:
		responses.Error(
			c,
			http.StatusBadRequest,
			"Invalid user status",
			nil,
		)
		return
	}

	if c.GetString("user_id") == targetID.String() &&
		status == models.UserStatus("disabled") {
		responses.Error(
			c,
			http.StatusBadRequest,
			"You cannot disable your own account",
			nil,
		)
		return
	}

	user, err := h.ur.FindByID(c.Request.Context(), targetID)
	if err != nil {
		responses.Error(
			c,
			http.StatusInternalServerError,
			"Failed to retrieve user",
			err,
		)
		return
	}

	if user == nil {
		responses.Error(
			c,
			http.StatusNotFound,
			"User not found",
			nil,
		)
		return
	}

	if err := h.ur.UpdateStatus(c.Request.Context(), targetID, status); err != nil {
		responses.Error(
			c,
			http.StatusInternalServerError,
			"Failed to update user status",
			err,
		)
		return
	}

	responses.Success(
		c,
		http.StatusOK,
		"User status updated successfully",
		gin.H{
			"user_id": targetID,
			"status":  status,
		},
	)
}

// UpdateUserRole changes a user's global role.
// Admin only.

func (h *UserHandler) UpdateUserRole(c *gin.Context) {
	targetID, ok := parseUserID(c)
	if !ok {
		return
	}

	var req UpdateUserRoleRequest

	if err := c.ShouldBindJSON(&req); err != nil {
		responses.Error(
			c,
			http.StatusBadRequest,
			"Invalid request body",
			err,
		)
		return
	}

	role := models.UserRole(req.Role)

	switch role {
	case "employee", "admin":
		// Valid role.
	default:
		responses.Error(
			c,
			http.StatusBadRequest,
			"Invalid user role",
			nil,
		)
		return
	}

	if c.GetString("user_id") == targetID.String() {
		responses.Error(
			c,
			http.StatusBadRequest,
			"You cannot change your own role",
			nil,
		)
		return
	}

	user, err := h.ur.FindByID(c.Request.Context(), targetID)
	if err != nil {
		responses.Error(
			c,
			http.StatusInternalServerError,
			"Failed to retrieve user",
			err,
		)
		return
	}

	if user == nil {
		responses.Error(
			c,
			http.StatusNotFound,
			"User not found",
			nil,
		)
		return
	}

	if err := h.ur.UpdateRole(c.Request.Context(), targetID, role); err != nil {
		responses.Error(
			c,
			http.StatusInternalServerError,
			"Failed to update user role",
			err,
		)
		return
	}

	responses.Success(
		c,
		http.StatusOK,
		"User role updated successfully",
		gin.H{
			"user_id": targetID,
			"role":    role,
		},
	)
}

// DeleteUser deletes a user.
// Admin only.

func (h *UserHandler) DeleteUser(c *gin.Context) {
	targetID, ok := parseUserID(c)
	if !ok {
		return
	}

	if c.GetString("user_id") == targetID.String() {
		responses.Error(
			c,
			http.StatusBadRequest,
			"You cannot delete your own account",
			nil,
		)
		return
	}

	user, err := h.ur.FindByID(c.Request.Context(), targetID)
	if err != nil {
		responses.Error(
			c,
			http.StatusInternalServerError,
			"Failed to retrieve user",
			err,
		)
		return
	}

	if user == nil {
		responses.Error(
			c,
			http.StatusNotFound,
			"User not found",
			nil,
		)
		return
	}

	if err := h.ur.Delete(c.Request.Context(), targetID); err != nil {
		responses.Error(
			c,
			http.StatusInternalServerError,
			"Failed to delete user",
			err,
		)
		return
	}

	responses.Success(
		c,
		http.StatusOK,
		"User deleted successfully",
		gin.H{
			"user_id": targetID,
		},
	)
}

// Helpers

func parseUserID(c *gin.Context) (uuid.UUID, bool) {
	id, err := uuid.Parse(c.Param("user_id"))
	if err != nil {
		responses.Error(
			c,
			http.StatusBadRequest,
			"Invalid user ID",
			err,
		)
		return uuid.Nil, false
	}

	return id, true
}

func canAccessUser(c *gin.Context, targetID uuid.UUID) bool {
	currentUserID := c.GetString("user_id")
	currentRole := c.GetString("user_role")

	return currentUserID == targetID.String() ||
		currentRole == "admin"
}

func cleanOptionalString(value *string) *string {
	if value == nil {
		return nil
	}

	cleaned := strings.TrimSpace(*value)

	if cleaned == "" {
		return nil
	}

	return &cleaned
}
