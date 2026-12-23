import { Link } from "react-router-dom";

export function ForbiddenPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-4 text-center">
      <p className="text-sm font-semibold text-red-600">403 Forbidden</p>
      <h1 className="mt-2 text-2xl font-bold text-slate-900">Access Denied</h1>
      <p className="mt-2 max-w-md text-sm text-slate-600">
        You do not have the required role or permission to view this resource.
      </p>
      <Link to="/dashboard" className="btn-primary mt-6">
        Return to Dashboard
      </Link>
    </div>
  );
}

export function NotFoundPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-50 px-4 text-center">
      <p className="text-sm font-semibold text-brand-600">404 Not Found</p>
      <h1 className="mt-2 text-2xl font-bold text-slate-900">Page not found</h1>
      <p className="mt-2 max-w-md text-sm text-slate-600">
        The page you requested does not exist or has been moved.
      </p>
      <Link to="/dashboard" className="btn-primary mt-6">
        Return to Dashboard
      </Link>
    </div>
  );
}
