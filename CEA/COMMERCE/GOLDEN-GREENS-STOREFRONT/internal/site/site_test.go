package site

import (
	"bytes"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func newTestHandler(t *testing.T) http.Handler {
	t.Helper()
	app, err := New()
	if err != nil {
		t.Fatalf("New() error = %v", err)
	}
	return app.Handler()
}

func request(t *testing.T, handler http.Handler, method, target string) *httptest.ResponseRecorder {
	t.Helper()
	req := httptest.NewRequest(method, target, nil)
	rec := httptest.NewRecorder()
	handler.ServeHTTP(rec, req)
	return rec
}

func TestPublicPages(t *testing.T) {
	handler := newTestHandler(t)
	tests := []struct {
		path       string
		status     int
		contains   string
		notContain string
	}{
		{path: "/", status: http.StatusOK, contains: "Среда для роста.", notContain: "12123123"},
		{path: "/catalog", status: http.StatusOK, contains: "Каталог формируется", notContain: "10.00$"},
		{path: "/catalog/agrochemistry", status: http.StatusOK, contains: "Агрохимия и питание"},
		{path: "/search?q=насос", status: http.StatusOK, contains: "насос"},
		{path: "/cart", status: http.StatusOK, contains: "хранение корзины пока не подключено"},
		{path: "/checkout", status: http.StatusOK, contains: "Оформление пока недоступно"},
		{path: "/about", status: http.StatusOK, contains: "О компании"},
		{path: "/healthz", status: http.StatusOK, contains: "ok"},
		{path: "/readyz", status: http.StatusOK, contains: "ready"},
		{path: "/catalog/not-a-category", status: http.StatusNotFound, contains: "404"},
		{path: "/catalog/products/not-a-real-product", status: http.StatusNotFound, contains: "404"},
		{path: "/no-such-route", status: http.StatusNotFound, contains: "404"},
	}
	for _, tt := range tests {
		t.Run(tt.path, func(t *testing.T) {
			got := request(t, handler, http.MethodGet, tt.path)
			if got.Code != tt.status {
				t.Fatalf("status = %d, want %d; body=%s", got.Code, tt.status, got.Body.String())
			}
			if !strings.Contains(got.Body.String(), tt.contains) {
				t.Errorf("body does not contain %q", tt.contains)
			}
			if tt.notContain != "" && strings.Contains(got.Body.String(), tt.notContain) {
				t.Errorf("body unexpectedly contains %q", tt.notContain)
			}
		})
	}
}

func TestSecurityHeaders(t *testing.T) {
	handler := newTestHandler(t)
	got := request(t, handler, http.MethodGet, "/")
	for name, want := range map[string]string{
		"X-Content-Type-Options":  "nosniff",
		"X-Frame-Options":         "DENY",
		"Referrer-Policy":         "strict-origin-when-cross-origin",
		"Content-Security-Policy": "default-src 'self'",
	} {
		if value := got.Header().Get(name); !strings.Contains(value, want) {
			t.Errorf("header %s = %q, want it to contain %q", name, value, want)
		}
	}
}

func TestUnsupportedMethodReturns405(t *testing.T) {
	handler := newTestHandler(t)
	got := request(t, handler, http.MethodPost, "/cart")
	if got.Code != http.StatusMethodNotAllowed {
		t.Fatalf("status = %d, want %d", got.Code, http.StatusMethodNotAllowed)
	}
	if got.Header().Get("Allow") == "" {
		t.Fatal("Allow header is empty")
	}
}

func TestSearchEscapesUserInput(t *testing.T) {
	handler := newTestHandler(t)
	got := request(t, handler, http.MethodGet, "/search?q=%3Cscript%3Ealert(1)%3C%2Fscript%3E")
	if got.Code != http.StatusOK {
		t.Fatalf("status = %d, want %d", got.Code, http.StatusOK)
	}
	if strings.Contains(got.Body.String(), "<script>alert(1)</script>") {
		t.Fatal("search query was not HTML-escaped")
	}
	if !strings.Contains(got.Body.String(), "&lt;script&gt;") {
		t.Fatal("escaped search query not found in body")
	}
}

func TestStaticAsset(t *testing.T) {
	handler := newTestHandler(t)
	got := request(t, handler, http.MethodGet, "/static/site.css")
	if got.Code != http.StatusOK {
		t.Fatalf("status = %d, want %d", got.Code, http.StatusOK)
	}
	if !strings.Contains(got.Header().Get("Content-Type"), "text/css") {
		t.Fatalf("Content-Type = %q, want CSS", got.Header().Get("Content-Type"))
	}
}

func TestProductTemplateRendersFixtureWithoutPublishingIt(t *testing.T) {
	app, err := New()
	if err != nil {
		t.Fatalf("New() error = %v", err)
	}
	data := PageData{
		Title:       "Fixture only",
		Description: "Template test fixture.",
		Path:        "/catalog/products/fixture-only",
		Product: &ProductView{
			Name:             "Fixture item",
			SKU:              "TEST-ONLY",
			CategoryName:     "Test category",
			CategorySlug:     "test-category",
			ShortDescription: "Test-only fixture, never exposed by a public route.",
			Published:        true,
			Purchasable:      false,
			Specs:            []ProductSpec{{Label: "Fixture attribute", Value: "Verified test value"}},
		},
	}
	var out bytes.Buffer
	if err := app.templates["product"].ExecuteTemplate(&out, "base.html", data); err != nil {
		t.Fatalf("execute product template: %v", err)
	}
	for _, want := range []string{"Fixture item", "TEST-ONLY", "Fixture attribute", "Покупка пока недоступна"} {
		if !strings.Contains(out.String(), want) {
			t.Errorf("rendered product template does not contain %q", want)
		}
	}
	if strings.Contains(out.String(), "10.00$") {
		t.Fatal("test fixture unexpectedly contains sample commercial price")
	}
}
