package handlers

import (
	"auth-service/internal/responses"
	"net/http"

	"github.com/gin-gonic/gin"
)

type HealthHandler struct {}

func NewHealthHandler() *HealthHandler {
	return &HealthHandler{}
}


func (h *HealthHandler) Liveness(c *gin.Context) () {
	responses.Success(
		c,
		http.StatusOK,
		"API is live",
		nil,
	)
	return
}

func (h *HealthHandler) Readiness(c *gin.Context) () {
	responses.Success(
		c,
		http.StatusOK,
		"API is ready",
		nil,
	)
	return
}