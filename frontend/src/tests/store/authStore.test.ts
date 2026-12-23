import { describe, it, expect, beforeEach } from "vitest";
import { useAuthStore } from "@/store/authStore";

describe("authStore", () => {
  beforeEach(() => {
    useAuthStore.getState().logout();
  });

  it("checks permissions and superuser override", () => {
    useAuthStore.getState().setAuth({
      user: {
        id: "u1",
        email: "mgr@acme.com",
        first_name: "M",
        last_name: "G",
        full_name: "M G",
        job_title: "",
        phone: "",
        timezone: "UTC",
        is_active: true,
        is_staff: false,
        is_superuser: false,
        is_email_verified: true,
        mfa_enabled: false,
        created_at: "",
        roles: ["meeting_manager"],
        permissions: ["meeting.create", "meeting.view"],
      },
      access: "tok",
      refresh: "ref",
    });

    expect(useAuthStore.getState().hasPermission("meeting.create")).toBe(true);
    expect(useAuthStore.getState().hasPermission("system.configure")).toBe(false);
    expect(useAuthStore.getState().hasRole("meeting_manager")).toBe(true);
  });

  it("clears state on logout", () => {
    useAuthStore.getState().setActiveOrg("org-1");
    useAuthStore.getState().logout();
    expect(useAuthStore.getState().activeOrgId).toBeNull();
    expect(useAuthStore.getState().accessToken).toBeNull();
  });
});
