import React from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const CATEGORY_NAMES = {
  programming_languages: "Languages",
  frameworks: "Frameworks",
  databases: "Databases",
  developer_tools: "Dev Tools",
  cloud_technologies: "Cloud/DevOps",
  soft_skills: "Soft Skills",
};

export function SkillCoverageChart({ detectedSkills = {} }) {
  const data = Object.entries(CATEGORY_NAMES).map(([key, label]) => ({
    category: label,
    count: (detectedSkills[key] || []).length,
  }));

  const total = data.reduce((acc, item) => acc + item.count, 0);
  if (total === 0) {
    return (
      <div className="h-64 flex items-center justify-center text-sm text-slate-400">
        Upload a resume to visualize categorized skills.
      </div>
    );
  }

  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 10, right: 16, left: -18, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
          <XAxis
            dataKey="category"
            tick={{ fontSize: 11, fill: "#64748b" }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            allowDecimals={false}
            tick={{ fontSize: 11, fill: "#64748b" }}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: "#ffffff",
              borderColor: "#e2e8f0",
              borderRadius: "12px",
              fontSize: "12px",
            }}
          />
          <Bar dataKey="count" name="Skills Detected" fill="#0f172a" radius={[8, 8, 0, 0]} barSize={32} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
