package routes

import "github.com/gin-gonic/gin"

func SetUpRouter() *gin.Engine {
	r := gin.Default()

	publicRoutes := r.Group("/api/v1") 
	{
		publicRoutes.GET("/auth/login")

	}
	protectedRoutes := r.Group("/api/v1") 
	{
		protectedRoutes.GET("/auth/test")
	}

	return r
}