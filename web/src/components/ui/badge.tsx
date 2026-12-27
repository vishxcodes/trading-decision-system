import { cva, type VariantProps } from "class-variance-authority";
import type { HTMLAttributes } from "react";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center rounded border px-2 py-0.5 text-[11px] font-medium leading-4 whitespace-nowrap",
  {
    variants: {
      variant: {
        neutral: "border-[#1F2937] bg-[#0B0F14] text-[#9CA3AF]",
        accent: "border-[#3B82F6]/40 bg-[#3B82F6]/10 text-[#60A5FA]",
        gain: "border-[#22C55E]/40 bg-[#22C55E]/10 text-[#22C55E]",
        loss: "border-[#EF4444]/40 bg-[#EF4444]/10 text-[#EF4444]",
        warn: "border-[#F59E0B]/40 bg-[#F59E0B]/10 text-[#F59E0B]",
      },
    },
    defaultVariants: {
      variant: "neutral",
    },
  }
);

export interface BadgeProps
  extends HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

export function Badge({ className, variant, ...props }: BadgeProps) {
  return <span className={cn(badgeVariants({ variant }), className)} {...props} />;
}
