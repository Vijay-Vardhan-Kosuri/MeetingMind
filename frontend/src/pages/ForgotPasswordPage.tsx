import { useState } from "react";
import { Link } from "react-router-dom";
import { authApi } from "@/services/api";

export function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const [token, setToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const handleRequest = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      const res = await authApi.requestPasswordReset(email);
      setSubmitted(true);
      if (res.data?.reset_token) {
        setToken(res.data.reset_token);
      }
      setMessage(res.data?.detail || "Check your email for reset instructions.");
    } catch {
      setError("Failed to process password reset request.");
    }
  };

  const handleConfirm = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      await authApi.confirmPasswordReset({
        token,
        new_password: newPassword,
        new_password_confirm: confirmPassword,
      });
      setMessage("Password reset complete. You can now sign in.");
    } catch (err: any) {
      setError(err.response?.data?.detail || "Invalid or expired token.");
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 px-4">
      <div className="w-full max-w-md card p-8">
        <Link to="/login" className="text-sm font-medium text-brand-600 hover:underline">
          Back to sign in
        </Link>
        <h1 className="mt-3 text-2xl font-bold text-slate-900">Reset your password</h1>

        {message && (
          <div className="mt-4 rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-800">
            {message}
          </div>
        )}
        {error && (
          <div className="mt-4 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
            {error}
          </div>
        )}

        {!submitted ? (
          <form onSubmit={handleRequest} className="mt-5 space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Email address</label>
              <input
                type="email"
                required
                className="input-field"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>
            <button type="submit" className="btn-primary w-full">
              Send reset instructions
            </button>
          </form>
        ) : (
          <form onSubmit={handleConfirm} className="mt-5 space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Reset token</label>
              <input
                required
                className="input-field"
                value={token}
                onChange={(e) => setToken(e.target.value)}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">New password</label>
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
              <label className="block text-sm font-medium text-slate-700 mb-1">Confirm password</label>
              <input
                type="password"
                required
                minLength={8}
                className="input-field"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
              />
            </div>
            <button type="submit" className="btn-primary w-full">
              Confirm new password
            </button>
          </form>
        )}
      </div>
    </div>
  );
}
