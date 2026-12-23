import { describe, it, expect, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { ProtectedRoute } from "@/components/auth/ProtectedRoute";
import { useAuthStore } from "@/store/authStore";

describe("ProtectedRoute", () => {
  beforeEach(() => {
    useAuthStore.getState().logout();
  });

  it("redirects unauthenticated users to /login", () => {
    render(
      <MemoryRouter initialEntries={["/dashboard"]}>
        <Routes>
          <Route path="/login" element={<div>Login Screen</div>} />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <div>Secret Dashboard</div>
              </ProtectedRoute>
            }
          />
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByText("Login Screen")).toBeInTheDocument();
  });

  it("redirects to /403 when missing required permission", () => {
    useAuthStore.getState().setAuth({
      user: {
        id: "1",
        email: "v@acme.com",
        first_name: "V",
        last_name: "U",
        full_name: "V U",
        job_title: "",
        phone: "",
        timezone: "UTC",
        is_active: true,
        is_staff: false,
        is_superuser: false,
        is_email_verified: true,
        mfa_enabled: false,
        created_at: "",
        roles: ["viewer"],
        permissions: ["meeting.view"],
      },
      access: "t",
      refresh: "r",
    });

    render(
      <MemoryRouter initialEntries={["/admin"]}>
        <Routes>
          <Route path="/403" element={<div>403 Forbidden</div>} />
          <Route
            path="/admin"
            element={
              <ProtectedRoute requiredPermission="system.configure">
                <div>Admin</div>
              </ProtectedRoute>
            }
          />
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByText("403 Forbidden")).toBeInTheDocument();
  });
});
