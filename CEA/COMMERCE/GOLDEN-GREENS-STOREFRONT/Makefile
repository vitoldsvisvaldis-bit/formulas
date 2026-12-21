.PHONY: check test vet build run clean

check: test vet build

test:
	go test ./...

vet:
	go vet ./...

build:
	mkdir -p bin
	go build -o bin/golden-greens ./cmd/site

run:
	go run ./cmd/site

clean:
	rm -rf bin
