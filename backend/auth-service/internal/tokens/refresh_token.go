package tokens

import (
	"errors"
	"fmt"
	"os"
	"strings"
	"time"

	"github.com/golang-jwt/jwt/v5"
)

const (
	RefreshTokenType = "refresh"
)

func getRefreshSecret() ([]byte, error) {
	secret := strings.TrimSpace(os.Getenv("JWT_REFRESH_SECRET"))

	if len([]byte(secret)) < 32 {
		return nil, errors.New("JWT_REFRESH_SECRET must contain at least 32 bytes")
	}
	return []byte(secret), nil
}

func GenerateRefreshToken(
	tokenID, userID, issuer string,
	expiry time.Duration,
) (string, error) {
	refreshSecret, err := getRefreshSecret()
	if err != nil {
		return "", err
	}

	now := time.Now().UTC()
	claims := TokenClaims{
		TokenType: RefreshTokenType,
		RegisteredClaims: jwt.RegisteredClaims{
			Issuer:    issuer,
			Subject:   userID,
			ID:        tokenID,
			IssuedAt:  jwt.NewNumericDate(now),
			NotBefore: jwt.NewNumericDate(now),
			ExpiresAt: jwt.NewNumericDate(now.Add(expiry)),
		},
	}

	token := jwt.NewWithClaims(
		jwt.SigningMethodHS256,
		claims,
	)
	signedToken, err := token.SignedString(refreshSecret)
	if err != nil {
		return "", fmt.Errorf("failed to sign refresh token: %w", err)
	}

	return signedToken, nil
}

func ValidateRefreshToken(
	tokenString string,
	issuer string,
) (*TokenClaims, error) {
	secret, err := getRefreshSecret()
	if err != nil {
		return nil, err
	}

	claims := &TokenClaims{}
	token, err := jwt.ParseWithClaims(
		tokenString,
		claims,
		func(token *jwt.Token) (any, error) {
			if token.Method != jwt.SigningMethodHS256 {
				return nil, errors.New("unexpected signing algorithm")
			}
			return secret, nil
		},
		jwt.WithValidMethods([]string{"HS256"}),
		jwt.WithIssuer(issuer),
		jwt.WithExpirationRequired(),
	)
	if err != nil {
		return nil, fmt.Errorf("invalid refresh token: %w", err)
	}

	if !token.Valid {
		return nil, errors.New("invalid refresh token")
	}

	if claims.TokenType != RefreshTokenType {
		return nil, errors.New("token is not a refresh token")
	}

	if claims.Subject == "" {
		return nil, errors.New("token subject is missing")
	}

	return claims, nil
}
