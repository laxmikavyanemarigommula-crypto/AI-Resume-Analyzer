import React from "react";
import { Badge } from "../ui/Badge";

const CATEGORY_META = [
  { key: "programming_languages", label: "Programming Languages", tone: "brand" },
  { key: "frameworks", label: "Frameworks & Libraries", tone: "sky" },
  { key: "databases", label: "Databases", tone: "violet" },
  { key: "developer_tools", label: "Developer Tools", tone: "neutral" },
  { key: "cloud_technologies", label: "Cloud & DevOps", tone: "success" },
  { key: "soft_skills", label: "Soft Skills", tone: "warning" },
];

export function SkillsCategoryGrid({ skillsByCategory = {} }) {
  const nonEmpty = CATEGORY_META.filter(
    (c) => Array.isArray(skillsByCategory[c.key]) && skillsByCategory[c.key].length > 0
  );

  if (!nonEmpty.length) {
    return (
      <p className="text-sm text-slate-500">
        No categorized skills were detected from this text yet.
      </p>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {nonEmpty.map(({ key, label, tone }) => (
        <div
          key={key}
          className="p-4 rounded-xl border border-slate-200/80 bg-slate-50/50"
        >
          <div className="flex items-center justify-between mb-2.5">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-600">
              {label}
            </span>
            <span className="text-xs font-medium text-slate-400">
              {skillsByCategory[key].length}
            </span>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {skillsByCategory[key].map((skill) => (
              <Badge key={skill} tone={tone}>
                {skill}
              </Badge>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
