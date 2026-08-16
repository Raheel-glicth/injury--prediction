"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useAuth } from "@/hooks/useAuth";

const links = [
  { href: "/", label: "Dashboard" },
  { href: "/predict", label: "New estimate" },
  { href: "/athletes", label: "Athletes" },
];

export function Nav() {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuth();

  return (
    <header className="border-b border-ink-200 bg-white">
      <div className="mx-auto flex max-w-6xl flex-col gap-4 px-4 py-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <Link href="/" className="text-lg font-semibold tracking-tight text-ink-900">
            Runner Injury Risk
          </Link>
          <p className="text-xs text-ink-700">Model estimate · not a diagnosis</p>
        </div>
        <nav className="flex flex-wrap items-center gap-2">
          {links.map((link) => {
            const active = pathname === link.href;
            return (
              <Link
                key={link.href}
                href={link.href}
                className={`rounded-full px-3 py-1.5 text-sm ${
                  active ? "bg-ink-900 text-white" : "text-ink-700 hover:bg-ink-100"
                }`}
              >
                {link.label}
              </Link>
            );
          })}
          {user ? (
            <button
              type="button"
              onClick={() => {
                logout();
                router.push("/login");
              }}
              className="rounded-full px-3 py-1.5 text-sm text-ink-700 hover:bg-ink-100"
            >
              Sign out
            </button>
          ) : (
            <Link href="/login" className="rounded-full px-3 py-1.5 text-sm text-ink-700 hover:bg-ink-100">
              Sign in
            </Link>
          )}
        </nav>
      </div>
    </header>
  );
}
