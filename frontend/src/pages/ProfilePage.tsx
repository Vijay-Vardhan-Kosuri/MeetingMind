import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ShieldCheck } from "lucide-react";
import { authApi } from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import { useToastStore } from "@/store/toastStore";

export function ProfilePage() {
  const { user, setUser } = useAuthStore();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const [firstName, setFirstName] = useState(user?.first_name || "");
  const [lastName, setLastName] = useState(user?.last_name || "");
  const [jobTitle, setJobTitle] = useState(user?.job_title || "");
  const [timezone, setTimezone] = useState(user?.timezone || "UTC");

  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [mfaSecret, setMfaSecret] = useState("");
  const [mfaCode, setMfaCode] = useState("");

  const { data: sessions } = useQuery({
    queryKey: ["auth-sessions"],
    queryFn: async () => (await authApi.sessions()).data,
  });

  const { data: history } = useQuery({
    queryKey: ["auth-login-history"],
    queryFn: async () => (await authApi.loginHistory()).data,
  });

  const updateProfile = useMutation({
    mutationFn: () =>
      authApi.updateProfile({
        first_name: firstName,
        last_name: lastName,
        job_title: jobTitle,
        timezone,
      }),
    onSuccess: (res) => {
      setUser(res.data);
      addToast({ type: "success", title: "Profile updated" });
    },
  });

  const changePassword = useMutation({
    mutationFn: () =>
      authApi.changePassword({
        current_password: currentPassword,
        new_password: newPassword,
        new_password_confirm: confirmPassword,
      }),
    onSuccess: () => {
      addToast({ type: "success", title: "Password updated" });
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
    },
    onError: (err: any) => {
      addToast({
        type: "error",
        title: "Password change failed",
        description: err.response?.data?.detail || "Verify current password.",
      });
    },
  });

  const setupMfa = useMutation({
    mutationFn: () => authApi.setupMfa(),
    onSuccess: (res) => {
      setMfaSecret(res.data.secret);
    },
  });

  const enableMfa = useMutation({
    mutationFn: () => authApi.enableMfa(mfaCode),
    onSuccess: async () => {
      const prof = await authApi.profile();
      setUser(prof.data);
      setMfaSecret("");
      setMfaCode("");
      addToast({ type: "success", title: "MFA enabled" });
    },
  });

  const disableMfa = useMutation({
    mutationFn: () => authApi.disableMfa(),
    onSuccess: async () => {
      const prof = await authApi.profile();
      setUser(prof.data);
      addToast({ type: "info", title: "MFA disabled" });
    },
  });

  const revokeSession = useMutation({
    mutationFn: (id: string) => authApi.revokeSession(id),
    onSuccess: () => {
      addToast({ type: "info", title: "Session revoked" });
      queryClient.invalidateQueries({ queryKey: ["auth-sessions"] });
    },
  });

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Profile & Security</h1>
        <p className="text-sm text-slate-600">
          Manage personal details, password, multi-factor authentication, and active sessions.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            updateProfile.mutate();
          }}
          className="card p-5 space-y-4"
        >
          <h2 className="text-base font-semibold text-slate-900">Personal Information</h2>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">First Name</label>
              <input className="input-field" value={firstName} onChange={(e) => setFirstName(e.target.value)} />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Last Name</label>
              <input className="input-field" value={lastName} onChange={(e) => setLastName(e.target.value)} />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Job Title</label>
            <input className="input-field" value={jobTitle} onChange={(e) => setJobTitle(e.target.value)} />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Timezone</label>
            <input className="input-field" value={timezone} onChange={(e) => setTimezone(e.target.value)} />
          </div>
          <button type="submit" className="btn-primary">
            Save Profile
          </button>
        </form>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            changePassword.mutate();
          }}
          className="card p-5 space-y-4"
        >
          <h2 className="text-base font-semibold text-slate-900">Change Password</h2>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Current Password</label>
            <input
              type="password"
              required
              className="input-field"
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">New Password</label>
            <input
              type="password"
              required
              minLength={8}
              className="input-field"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Confirm New Password</label>
            <input
              type="password"
              required
              minLength={8}
              className="input-field"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
            />
          </div>
          <button type="submit" className="btn-secondary">
            Update Password
          </button>
        </form>
      </div>

      {/* MFA */}
      <div className="card p-5 space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-5 w-5 text-brand-600" />
            <div>
              <h2 className="text-base font-semibold text-slate-900">Multi-Factor Authentication</h2>
              <p className="text-xs text-slate-500">
                Status: {user?.mfa_enabled ? "Enabled" : "Disabled"}
              </p>
            </div>
          </div>
          {user?.mfa_enabled ? (
            <button onClick={() => disableMfa.mutate()} className="btn-danger text-xs">
              Disable MFA
            </button>
          ) : (
            <button onClick={() => setupMfa.mutate()} className="btn-primary text-xs">
              Setup MFA
            </button>
          )}
        </div>

        {mfaSecret && (
          <div className="rounded-lg bg-slate-50 p-4 space-y-3">
            <p className="text-xs text-slate-700">
              Add this TOTP secret to your authenticator app: <code className="font-mono font-bold">{mfaSecret}</code>
            </p>
            <div className="flex gap-2">
              <input
                className="input-field w-40"
                placeholder="6-digit code"
                value={mfaCode}
                onChange={(e) => setMfaCode(e.target.value)}
              />
              <button onClick={() => enableMfa.mutate()} className="btn-primary text-xs">
                Verify & Enable
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Active Sessions & Login History */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-5 space-y-3">
          <h2 className="text-base font-semibold text-slate-900">Active Sessions</h2>
          <div className="divide-y divide-slate-100">
            {(sessions || []).map((s: any) => (
              <div key={s.id} className="flex items-center justify-between py-2.5 text-xs">
                <div className="min-w-0">
                  <p className="truncate font-medium text-slate-800">{s.device_name}</p>
                  <p className="text-slate-500">{s.ip_address || "Local"}</p>
                </div>
                <button
                  onClick={() => revokeSession.mutate(s.id)}
                  className="text-red-600 hover:underline font-medium"
                >
                  Revoke
                </button>
              </div>
            ))}
          </div>
        </div>

        <div className="card p-5 space-y-3">
          <h2 className="text-base font-semibold text-slate-900">Recent Login History</h2>
          <div className="divide-y divide-slate-100 max-h-60 overflow-y-auto">
            {(history || []).map((h: any) => (
              <div key={h.id} className="flex items-center justify-between py-2 text-xs">
                <div>
                  <p className={h.success ? "text-emerald-700 font-medium" : "text-red-600 font-medium"}>
                    {h.success ? "Successful login" : h.failure_reason || "Failed attempt"}
                  </p>
                  <p className="text-slate-500">{h.ip_address || "Local"}</p>
                </div>
                <span className="text-slate-400">
                  {new Date(h.created_at).toLocaleString()}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
