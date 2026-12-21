.PHONY: fmt test race vet build verify run clean

fmt:
	gofmt -w ./cmd ./internal

test:
	go test ./...

race:
	go test -race ./...

vet:
	go vet ./...

build:
	mkdir -p build
	CGO_ENABLED=0 go build -trimpath -ldflags='-s -w' -o build/cps-control-center ./cmd/cps-control-center

verify:
	@test -z "$$(gofmt -l ./cmd ./internal)" || (gofmt -l ./cmd ./internal; exit 1)
	go test ./...
	go test -race ./...
	go vet ./...
	node --check internal/app/web/app.js
	mkdir -p build
	CGO_ENABLED=0 go build -trimpath -o build/cps-control-center ./cmd/cps-control-center

run:
	go run ./cmd/cps-control-center

clean:
	rm -rf build
