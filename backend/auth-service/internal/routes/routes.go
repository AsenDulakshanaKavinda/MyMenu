package routes

import (
	"auth-service/internal/emails"
	"auth-service/internal/handlers"
	middleware "auth-service/internal/middlewares"
	"auth-service/internal/repositories"
	"database/sql"

	"github.com/gin-gonic/gin"
)

func SetUpRouter(
	db *sql.DB,
) *gin.Engine {
	r := gin.Default()



	// repositories 
	ur := repositories.NewUserRepository(db)
	sr := repositories.NewRefreshTokenRepository(db)
	ev := repositories.NewEmailVerificationRepository(db)
	pr := repositories.NewPasswordResetRepository(db)
	// al := repositories.NewAuditLogRepository(db)

	// services
	es := emails.NewEmailService("a", "b", "c", "d")

	// handlers
	authHandler := handlers.NewAuthHandler(ur, ev, pr, sr, es)
	userHandler := handlers.NewUserHandler(ur)
	healthHandler := handlers.NewHealthHandler()


	// Health check endpoints
	r.GET("/health/live", healthHandler.Liveness)
	r.GET("/health/ready", healthHandler.Readiness)

	api := r.Group("/api/v1")
	{
		auth := api.Group("/auth")
		{
			// Public authentication endpoints
			auth.POST("/register", authHandler.Register)
			auth.POST("/login", authHandler.Login)
			auth.POST("/refresh", authHandler.Refresh)

			// Email verification
			auth.GET("/email/verify", authHandler.VerifyEmail)
			auth.POST("/email/resend-verification", authHandler.ResendVerification)

			// Password management
			auth.POST("/password/forgot", authHandler.ForgotPassword)
			auth.POST("/password/reset", authHandler.ResetPassword)
		}

		// Protected routes
		protected := api.Group("/")
		protected.Use(middleware.AuthMiddleware(
			"keys/public.pem",
			"auth-service",
		))
		{
			auth := protected.Group("/auth")
			{
				auth.POST("/logout", authHandler.Logout)
				auth.POST("/logout-all", authHandler.LogoutAll)
				auth.POST("/password/change", authHandler.ChangePassword)

				auth.GET("/me", authHandler.GetCurrentUser)
			}

			users := protected.Group("/users")
			{
				users.GET("/:user_id", userHandler.GetUser)
				users.PATCH("/:user_id", userHandler.UpdateUser)
			}

			// Admin-only routes
			admin := protected.Group("/admin")
			admin.Use(middleware.RequireRole("admin"))
			{
				admin.GET("/users", userHandler.ListUsers)
				admin.GET("/users/:user_id", userHandler.GetUser)
				admin.PATCH("/users/:user_id/status", userHandler.UpdateUserStatus)
				admin.PATCH("/users/:user_id/role", userHandler.UpdateUserRole)
				admin.DELETE("/users/:user_id", userHandler.DeleteUser)
			}
		}
	}

	return r
}
