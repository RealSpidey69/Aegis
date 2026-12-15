import { Slot } from "@radix-ui/react-slot";
import { cva } from "class-variance-authority";
import type { ComponentProps } from "react";
const styles = cva(
  "inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-colors disabled:opacity-50",
  {
    variants: {
      variant: {
        default: "bg-indigo-500 text-white hover:bg-indigo-400",
        outline: "border border-slate-700 hover:bg-slate-800",
      },
    },
  },
);
export function Button({
  asChild = false,
  variant = "default",
  className = "",
  ...props
}: ComponentProps<"button"> & {
  asChild?: boolean;
  variant?: "default" | "outline";
}) {
  const Comp = asChild ? Slot : "button";
  return <Comp className={styles({ variant, className })} {...props} />;
}
