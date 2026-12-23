import { describe, it, expect, beforeEach } from "vitest";
import { render, screen } from "@testing-library/react";
import { PermissionGate } from "@/components/auth/PermissionGate";
import { useAuthStore } from "@/store/authStore";

describe("PermissionGate", () => {
  beforeEach(() => {
    useAuthStore.getState().logout();
  });

  it("renders children when user has permission", () => {
    useAuthStore.getState().setAuth({
      user: {
        id: "u1",
        email: "a@b.com",
        first_name: "A",
        last_name: "B",
        full_name: "A B",
        job_title: "",
        phone: "",
        timezone: "UTC",
        is_active: true,
        is_staff: false,
        is_superuser: false,
        is_email_verified: true,
        mfa_enabled: false,
        created_at: "",
        roles: ["member"],
        permissions: ["task.update"],
      },
      access: "tok",
      refresh: "ref",
    });

    render(
      <PermissionGate permission="task.update">
        <button>Update Task</button>
      </PermissionGate>
    );
    expect(screen.getByText("Update Task")).toBeInTheDocument();
  });

  it("hides children and shows fallback when lacking permission", () => {
    render(
      <PermissionGate permission="system.configure" fallback={<span>Restricted</span>}>
        <button>System Config</button>
      </PermissionGate>
    );
    expect(screen.queryByText("System Config")).not.toBeInTheDocument();
    expect(screen.getByText("Restricted")).toBeInTheDocument();
  });
});
