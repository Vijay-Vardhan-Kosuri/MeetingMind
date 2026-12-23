import React, { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  BarChart3,
  Bell,
  Building2,
  Calendar,
  CheckSquare,
  FileText,
  LayoutDashboard,
  LogOut,
  Menu,
  Search,
  Settings,
  Shield,
  Sliders,
  UserCircle,
  Video,
  X,
} from "lucide-react";
import { useAuthStore } from "@/store/authStore";
import { authApi, notificationApi, orgApi } from "@/services/api";
import type { Organization } from "@/types";

export function AppLayout({ children }: { children: React.ReactNode }) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const navigate = useNavigate();
  const { user, refreshToken, sessionId, activeOrgId, setActiveOrg, logout, hasPermission, hasRole } =
    useAuthStore();

  const { data: orgsData } = useQuery({
    queryKey: ["organizations"],
    queryFn: async () => (await orgApi.list()).data,
  });

  const { data: unreadData } = useQuery({
    queryKey: ["notifications-unread"],
    queryFn: async () => (await notificationApi.unreadCount()).data,
    refetchInterval: 30000,
  });

  const orgs: Organization[] = orgsData?.results || orgsData || [];
  const unreadCount: number = unreadData?.unread_count || 0;

  const handleLogout = async () => {
    try {
      await authApi.logout({ refresh: refreshToken, session_id: sessionId });
    } catch {
      // ignore
    }
    logout();
    navigate("/login");
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchTerm.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchTerm.trim())}`);
    }
  };

  const navItems = [
    { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard, show: true },
    { to: "/meetings", label: "Meetings", icon: Video, show: true },
    { to: "/tasks", label: "Tasks", icon: CheckSquare, show: true },
    { to: "/calendar", label: "Calendar", icon: Calendar, show: true },
    { to: "/search", label: "Knowledge Search", icon: Search, show: true },
    { to: "/analytics", label: "Analytics", icon: BarChart3, show: true },
    { to: "/reports", label: "Reports", icon: FileText, show: true },
    { to: "/notifications", label: "Notifications", icon: Bell, show: true, badge: unreadCount },
    {
      to: activeOrgId ? `/organizations/${activeOrgId}` : "/organizations",
      label: "Organization",
      icon: Building2,
      show: true,
    },
    { to: "/rbac", label: "Roles & Permissions", icon: Shield, show: hasPermission("role.manage") },
    { to: "/audit-logs", label: "Audit Logs", icon: FileText, show: hasPermission("audit.view") },
    { to: "/admin", label: "Super Admin", icon: Sliders, show: hasRole("super_admin") || user?.is_superuser },
    { to: "/profile", label: "Profile & Security", icon: UserCircle, show: true },
  ];

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-slate-900/40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Fixed Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-slate-200 bg-white transition-transform lg:static lg:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-16 items-center justify-between border-b border-slate-200 px-5">
          <Link to="/dashboard" className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 text-white font-bold text-sm">
              MM
            </div>
            <span className="text-base font-semibold tracking-tight text-slate-900">
              MeetingMind
            </span>
          </Link>
          <button
            className="lg:hidden text-slate-500"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close sidebar"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Organization Switcher */}
        <div className="border-b border-slate-100 p-3">
          <label className="block text-[11px] font-medium uppercase tracking-wider text-slate-400 mb-1">
            Active Organization
          </label>
          <select
            value={activeOrgId || ""}
            onChange={(e) => setActiveOrg(e.target.value || null)}
            className="w-full rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs font-medium text-slate-700 focus:border-brand-500 focus:outline-none"
          >
            <option value="">All Authorized Orgs</option>
            {orgs.map((org) => (
              <option key={org.id} value={org.id}>
                {org.name}
              </option>
            ))}
          </select>
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-3 space-y-1">
          {navItems
            .filter((item) => item.show)
            .map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={() => setSidebarOpen(false)}
                  className={({ isActive }) =>
                    `flex items-center justify-between rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                      isActive
                        ? "bg-brand-50 text-brand-700"
                        : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                    }`
                  }
                >
                  <span className="flex items-center gap-2.5">
                    <Icon className="h-4 w-4 shrink-0" />
                    {item.label}
                  </span>
                  {item.badge ? (
                    <span className="rounded-full bg-brand-600 px-2 py-0.5 text-[11px] font-semibold text-white">
                      {item.badge}
                    </span>
                  ) : null}
                </NavLink>
              );
            })}
        </nav>

        <div className="border-t border-slate-200 p-3">
          <div className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2">
            <div className="min-w-0">
              <p className="truncate text-xs font-semibold text-slate-900">
                {user?.full_name || user?.email}
              </p>
              <p className="truncate text-[11px] text-slate-500">{user?.email}</p>
            </div>
            <button
              onClick={handleLogout}
              className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-200 hover:text-slate-700"
              title="Log out"
              aria-label="Log out"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex flex-1 flex-col overflow-hidden">
        <header className="flex h-16 shrink-0 items-center justify-between border-b border-slate-200 bg-white px-4 lg:px-6">
          <div className="flex items-center gap-3 flex-1">
            <button
              onClick={() => setSidebarOpen(true)}
              className="rounded-lg p-2 text-slate-500 hover:bg-slate-100 lg:hidden"
              aria-label="Open sidebar"
            >
              <Menu className="h-5 w-5" />
            </button>
            <form onSubmit={handleSearchSubmit} className="relative max-w-md w-full">
              <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
              <input
                type="search"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Search meetings, transcripts, decisions, tasks..."
                className="w-full rounded-lg border border-slate-200 bg-slate-50 py-1.5 pl-9 pr-3 text-sm text-slate-900 placeholder-slate-400 focus:border-brand-500 focus:bg-white focus:outline-none"
              />
            </form>
          </div>

          <div className="flex items-center gap-2">
            <Link
              to="/meetings/new"
              className="btn-primary text-xs px-3 py-1.5"
            >
              New Meeting
            </Link>
            <Link
              to="/notifications"
              className="relative rounded-lg p-2 text-slate-500 hover:bg-slate-100"
              aria-label="Notifications"
            >
              <Bell className="h-5 w-5" />
              {unreadCount > 0 && (
                <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-red-600" />
              )}
            </Link>
            <Link
              to="/profile"
              className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
              aria-label="Profile settings"
            >
              <Settings className="h-5 w-5" />
            </Link>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-4 lg:p-6">{children}</main>
      </div>
    </div>
  );
}
