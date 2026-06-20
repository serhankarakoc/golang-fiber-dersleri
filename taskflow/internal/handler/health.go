package handler

import "github.com/gofiber/fiber/v3"

// Health liveness/readiness için basit kontrol.
func Health(c fiber.Ctx) error {
	return c.JSON(fiber.Map{
		"status": "ok",
	})
}

// Version API sürüm bilgisi.
func Version(c fiber.Ctx) error {
	return c.JSON(fiber.Map{
		"name":    "TaskFlow API",
		"version": "0.1.0",
	})
}
