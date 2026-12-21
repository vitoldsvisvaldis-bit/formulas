package main

import (
	"context"
	"errors"
	"log/slog"
	"net"
	"net/http"
	"os"
	"os/signal"
	"path/filepath"
	"strings"
	"syscall"
	"time"

	"cps-control-center/internal/app"
	"cps-control-center/internal/store"
)

func main() {
	logger := slog.New(slog.NewTextHandler(os.Stdout, &slog.HandlerOptions{Level: slog.LevelInfo}))
	host := env("CPS_HOST", "127.0.0.1")
	port := env("CPS_PORT", "8088")
	dataDir := env("CPS_DATA_DIR", filepath.Join("var", "cps-control-center"))
	addr := net.JoinHostPort(host, port)
	if host != "127.0.0.1" && host != "localhost" && host != "::1" {
		logger.Warn("server is not bound exclusively to loopback; prototype has no authentication and must not be exposed to an untrusted network", "host", host)
	}
	st, err := store.Open(dataDir)
	if err != nil {
		logger.Error("open state", "error", err)
		os.Exit(1)
	}
	application := app.New(st, logger)
	srv := &http.Server{Addr: addr, Handler: application.Handler(), ReadHeaderTimeout: 5 * time.Second, ReadTimeout: 10 * time.Second, WriteTimeout: 15 * time.Second, IdleTimeout: 60 * time.Second, MaxHeaderBytes: 1 << 20}
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	go func() {
		<-ctx.Done()
		shutdownCtx, cancel := context.WithTimeout(context.Background(), 8*time.Second)
		defer cancel()
		if err := srv.Shutdown(shutdownCtx); err != nil {
			logger.Error("graceful shutdown", "error", err)
		}
	}()
	logger.Info("CPS Control Center starting", "address", "http://"+addr, "mode", "DEMO", "data_dir", dataDir)
	if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
		logger.Error("server stopped", "error", err)
		os.Exit(1)
	}
	logger.Info("server stopped")
}
func env(key, fallback string) string {
	v := strings.TrimSpace(os.Getenv(key))
	if v == "" {
		return fallback
	}
	return v
}
