package config

import (
	"fmt"
	"os"
	"strconv"
)

// Config uygulama yapılandırması — 12-factor: ortam değişkenlerinden okunur.
type Config struct {
	AppName string
	Env     string
	Port    int
}

// Load .env veya sistem ortamından config yükler.
func Load() (Config, error) {
	port, err := strconv.Atoi(getEnv("PORT", "3000"))
	if err != nil {
		return Config{}, fmt.Errorf("PORT geçersiz: %w", err)
	}
	return Config{
		AppName: getEnv("APP_NAME", "taskflow"),
		Env:     getEnv("APP_ENV", "development"),
		Port:    port,
	}, nil
}

func (c Config) Addr() string {
	return fmt.Sprintf(":%d", c.Port)
}

func getEnv(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}
