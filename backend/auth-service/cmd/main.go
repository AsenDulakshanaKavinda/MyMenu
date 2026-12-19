package main

import (
	"auth-service/internal/routes"
	"auth-service/store"
	"context"
	"errors"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/joho/godotenv"
)



func main() {

	// production or debug mode
	gin.SetMode(gin.DebugMode)

	// load config

	// load .env
	err := godotenv.Load()
	if err != nil {
		log.Println("No .env file found, falling back to system environment")
	}

	// database connection
	db, err := store.GetDB(os.Getenv("DATABASE_URL"))
	if err != nil {
		log.Fatalf("%s", err.Error())
	}

	// initialize router
	router := routes.SetUpRouter(db)

	// configure HTTP server
	server := &http.Server{
		Addr:         ":8080",
        Handler:      router,
        ReadTimeout:  10 * time.Second,
        WriteTimeout: 15 * time.Second,
        IdleTimeout:  60 * time.Second,
	}

	// Start server in a goroutine
    go func() {
        log.Printf("Server starting on :8080 \n")

        if err := server.ListenAndServe(); err != nil &&
            !errors.Is(err, http.ErrServerClosed) {
            log.Fatalf("Server error: %v", err)
        }
    }()

    // Listen for termination signals
    quit := make(chan os.Signal, 1)

	signal.Notify(
        quit,
        syscall.SIGINT,
        syscall.SIGTERM,
    )

	// Block until termination signal
    sig := <-quit

	log.Printf("Received signal: %v", sig)
    log.Println("Shutting down server...")

	// Give active requests time to finish
    ctx, cancel := context.WithTimeout(
        context.Background(),
        30*time.Second,
    )
    defer cancel()

    // Graceful shutdown
    if err := server.Shutdown(ctx); err != nil {
        log.Printf("Graceful shutdown failed: %v", err)

        // Force shutdown if timeout exceeded
        if err := server.Close(); err != nil {
            log.Printf("Force shutdown failed: %v", err)
        }
    }

    // Close database connection
    if db != nil {
        if err := db.Close(); err != nil {
            log.Printf("Database close error: %v", err)
        }
    }

    log.Println("Server stopped successfully")
}

