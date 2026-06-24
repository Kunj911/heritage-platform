"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../stores/auth";
import { useUIStore } from "../../stores/ui";
import { Input } from "../../components/ui/Input";
import { Button } from "../../components/ui/Button";
import Link from "next/link";
import { useEffect } from "react";

const loginSchema = z.object({
  email: z.string().min(1, "Email is required").email("Invalid email format"),
  password: z.string().min(6, "Password must be at least 6 characters"),
});

type LoginSchema = z.infer<typeof loginSchema>;

export default function LoginPage() {
  const router = useRouter();
  const { login, isAuthenticated, error: authError, clearError } = useAuthStore();
  const addToast = useUIStore((state) => state.addToast);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginSchema>({
    resolver: zodResolver(loginSchema),
  });

  useEffect(() => {
    clearError();
    if (isAuthenticated) {
      router.push("/");
    }
  }, [isAuthenticated, router, clearError]);

  const onSubmit = async (data: LoginSchema) => {
    try {
      await login(data);
      addToast("success", "Successfully logged in!");
      router.push("/");
    } catch (err: any) {
      addToast("error", err?.message || "Login failed, please check credentials.");
    }
  };

  const FEATURES = [
    { title: "Family Tree", desc: "Build & explore your family tree across generations", icon: "🌳", href: "/family/tree" },
    { title: "Members", desc: "Directory with bios, photos & life stories", icon: "👨‍👩‍👧‍👦", href: "/family/members" },
    { title: "Traditions", desc: "Festivals, rituals & customs passed down", icon: "🎉", href: "/family/traditions" },
    { title: "Recipes", desc: "Traditional family recipes & cooking methods", icon: "🍲", href: "/family/recipes" },
    { title: "Stories", desc: "Oral histories & family narratives", icon: "📖", href: "/family/stories" },
    { title: "Migrations", desc: "Your family's journey across regions", icon: "🗺️", href: "/family/migrations" },
  ];

  return (
    <main className="flex-1 flex flex-col items-center justify-center p-6 min-h-[80vh] relative">
      <div className="absolute top-10 left-10 w-72 h-72 rounded-full bg-primary/5 blur-3xl -z-10" />
      <div className="absolute bottom-10 right-10 w-72 h-72 rounded-full bg-secondary/5 blur-3xl -z-10" />

      <div className="w-full max-w-6xl flex flex-col lg:flex-row items-start gap-10">
        {/* Left side - Feature Showcase */}
        <div className="flex-1 w-full space-y-6">
          <div className="space-y-2">
            <h1 className="text-3xl sm:text-4xl font-bold font-display text-text tracking-tight">
              Preserve Your{" "}
              <span className="text-primary">Family Heritage</span>
            </h1>
            <p className="text-base text-text-secondary max-w-lg">
              Document your family&apos;s unique history, traditions, recipes, and stories for generations to come.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {FEATURES.map((f) => (
              <div
                key={f.title}
                className="rounded-xl border border-border bg-bg-card p-4 hover:shadow-md hover:border-primary/30 transition-all group"
              >
                <div className="text-xl mb-1.5">{f.icon}</div>
                <h3 className="font-semibold text-sm text-text group-hover:text-primary transition-colors">{f.title}</h3>
                <p className="text-xs text-text-secondary mt-0.5">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Right side - Login Form */}
        <div className="w-full max-w-md shrink-0 p-8 rounded-xl border border-border bg-bg-card shadow-lg space-y-6 text-left">
          <div className="space-y-1.5 text-center">
            <h2 className="text-2xl font-bold font-display text-text tracking-tight">
              Welcome Back
            </h2>
            <p className="text-sm text-text-secondary">
              Sign in to explore your family&apos;s heritage.
            </p>
          </div>

          {authError && (
            <div className="p-3 rounded-lg bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-sm text-red-600 dark:text-red-400 font-medium">
              {authError}
            </div>
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <Input
              label="Email Address"
              placeholder="name@example.com"
              error={errors.email?.message}
              {...register("email")}
            />
            <Input
              label="Password"
              type="password"
              placeholder="••••••••"
              error={errors.password?.message}
              {...register("password")}
            />

            <div className="text-right">
              <span className="text-xs font-semibold text-primary hover:underline cursor-pointer">
                Forgot password?
              </span>
            </div>

            <Button type="submit" className="w-full mt-2" isLoading={isSubmitting}>
              Sign In
            </Button>
          </form>

          <div className="pt-2 text-center text-sm text-text-secondary">
            {"Don't have an account? "}
            <Link href="/register" className="font-semibold text-primary hover:underline">
              Register now
            </Link>
          </div>
        </div>
      </div>
    </main>
  );
}
