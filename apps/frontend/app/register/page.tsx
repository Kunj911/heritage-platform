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

const registerSchema = z.object({
  first_name: z.string().min(1, "First name is required"),
  last_name: z.string().min(1, "Last name is required"),
  email: z.string().min(1, "Email is required").email("Invalid email format"),
  password: z.string().min(6, "Password must be at least 6 characters"),
  confirmPassword: z.string().min(6, "Confirm password is required"),
}).refine((data) => data.password === data.confirmPassword, {
  message: "Passwords do not match",
  path: ["confirmPassword"],
});

type RegisterSchema = z.infer<typeof registerSchema>;

export default function RegisterPage() {
  const router = useRouter();
  const { register: registerUser, isAuthenticated, error: authError, clearError } = useAuthStore();
  const addToast = useUIStore((state) => state.addToast);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterSchema>({
    resolver: zodResolver(registerSchema),
  });

  useEffect(() => {
    clearError();
    if (isAuthenticated) {
      router.push("/");
    }
  }, [isAuthenticated, router, clearError]);

  const onSubmit = async (data: RegisterSchema) => {
    try {
      const { confirmPassword, ...payload } = data;
      await registerUser(payload);
      addToast("success", "Successfully registered! You can now log in.");
      router.push("/login");
    } catch (err: any) {
      addToast("error", err?.message || "Registration failed. Email might be registered.");
    }
  };

  return (
    <main className="flex-1 flex items-center justify-center p-6 min-h-[85vh] relative">
      <div className="absolute top-10 right-10 w-72 h-72 rounded-full bg-secondary/5 blur-3xl -z-10" />
      <div className="absolute bottom-10 left-10 w-72 h-72 rounded-full bg-primary/5 blur-3xl -z-10" />

      <div className="max-w-md w-full p-8 rounded-xl border border-border bg-bg-card shadow-lg space-y-6 text-left">
        <div className="space-y-1.5 text-center">
          <h1 className="text-2xl sm:text-3xl font-bold font-display text-text tracking-tight">
            Create Account
          </h1>
          <p className="text-sm text-text-secondary">
            Start preserving your family&apos;s heritage today.
          </p>
        </div>

        {authError && (
          <div className="p-3 rounded-lg bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-sm text-red-600 dark:text-red-400 font-medium">
            {authError}
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <Input
              label="First Name"
              placeholder="First"
              error={errors.first_name?.message}
              {...register("first_name")}
            />
            <Input
              label="Last Name"
              placeholder="Last"
              error={errors.last_name?.message}
              {...register("last_name")}
            />
          </div>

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

          <Input
            label="Confirm Password"
            type="password"
            placeholder="••••••••"
            error={errors.confirmPassword?.message}
            {...register("confirmPassword")}
          />

          <Button type="submit" className="w-full mt-2" isLoading={isSubmitting}>
            Register
          </Button>
        </form>

        <div className="pt-2 text-center text-sm text-text-secondary">
          Already have an account?{" "}
          <Link href="/login" className="font-semibold text-primary hover:underline">
            Sign In
          </Link>
        </div>
      </div>
    </main>
  );
}
