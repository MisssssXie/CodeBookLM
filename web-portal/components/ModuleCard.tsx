import { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

interface ModuleCardProps {
    title: string;
    description: string;
    icon?: LucideIcon;
    onClick?: () => void;
    isActive?: boolean;
}

export default function ModuleCard({ title, description, isActive, onClick }: ModuleCardProps) {
    return (
        <div
            onClick={onClick}
            className={cn(
                "cursor-pointer p-6 rounded-xl border transition-all duration-200",
                isActive
                    ? "border-blue-500 bg-blue-50 ring-2 ring-blue-200"
                    : "border-slate-200 bg-white hover:border-blue-300 hover:shadow-md"
            )}
        >
            <h3 className="text-lg font-bold text-slate-900 mb-2">{title}</h3>
            <p className="text-sm text-slate-500 line-clamp-2">{description}</p>
        </div>
    );
}
