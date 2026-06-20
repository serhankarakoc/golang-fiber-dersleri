.PHONY: run build test lint fmt tidy docker-up docker-down

run:
	go run ./cmd/api

build:
	go build -o bin/api.exe ./cmd/api

test:
	go test ./... -cover

lint:
	golangci-lint run ./...

fmt:
	gofmt -w .
	goimports -w .

tidy:
	go mod tidy

docker-up:
	docker compose -f sablonlar/docker-compose.yml up -d

docker-down:
	docker compose -f sablonlar/docker-compose.yml down
