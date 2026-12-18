
package middleware

import (
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/google/uuid"

	"auth-service/internal/tokens"
)

func AuthMiddleware(publicKeyPath string, issuer string) gin.HandlerFunc {
	// Load the public key once when the middleware is initialized,
	// not on every incoming request.
	publicKey, err := tokens.LoadPublicKey(publicKeyPath)
	if err != nil {
		panic("failed to load JWT public key: " + err.Error())
	}

	return func(c *gin.Context) {
		// 1. Get Authorization header.
		authHeader := c.GetHeader("Authorization")
		if authHeader == "" {
			unauthorized(c, "Authorization header is required")
			return
		}

		// 2. Extract Bearer token.
		parts := strings.Fields(authHeader)

		if len(parts) != 2 || !strings.EqualFold(parts[0], "Bearer") {
			unauthorized(c, "Invalid authorization header")
			return
		}

		tokenString := parts[1]

		// 3. Validate access token.
		claims, err := tokens.ValidateAuthToken(
			tokenString,
			publicKey,
			issuer,
		)
		if err != nil {
			unauthorized(c, "Invalid or expired access token")
			return
		}

		// 4. Validate user ID.
		userID := claims.Subject

		if _, err := uuid.Parse(userID); err != nil {
			unauthorized(c, "Invalid user identity")
			return
		}

		// 5. Validate role.
		if claims.Role == "" {
			unauthorized(c, "Invalid user role")
			return
		}

		// 6. Store authenticated identity in Gin context.
		c.Set("user_id", userID)
		c.Set("user_role", claims.Role)

		// 7. Continue to the next handler.
		c.Next()
	}
}

func unauthorized(c *gin.Context, message string) {
	c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{
		"success": false,
		"error": gin.H{
			"message": message,
		},
	})
}
