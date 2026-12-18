
package middleware

import (
	"net/http"

	"github.com/gin-gonic/gin"
)

func RequireRole(allowedRoles ...string) gin.HandlerFunc {
	return func(c *gin.Context) {
		// Get authenticated user's role from AuthMiddleware.
		userRole := c.GetString("user_role")

		if userRole == "" {
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{
				"success": false,
				"error": gin.H{
					"message": "Authentication required",
				},
			})
			return
		}

		// Check whether the user has an allowed role.
		for _, role := range allowedRoles {
			if userRole == role {
				c.Next()
				return
			}
		}

		// User is authenticated but does not have permission.
		c.AbortWithStatusJSON(http.StatusForbidden, gin.H{
			"success": false,
			"error": gin.H{
				"message": "You do not have permission to access this resource",
			},
		})
	}
}
