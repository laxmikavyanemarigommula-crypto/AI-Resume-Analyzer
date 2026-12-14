import React, { useState } from "react";
import { KeyRound, Save, UserCheck } from "lucide-react";
import api, { extractErrorMessage } from "../api/client";
import { Button } from "../components/ui/Button";
import { Card, CardHeader } from "../components/ui/Card";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

export function ProfilePage() {
  const { user, updateUserLocal } = useAuth();
  const toast = useToast();

  const [profile, setProfile] = useState({
    full_name: user?.full_name || "",
    headline: user?.headline || "",
    target_role: user?.target_role || "",
    experience_level: user?.experience_level || "Student / Fresher",
    location: user?.location || "",
    bio: user?.bio || "",
  });
  const [savingProfile, setSavingProfile] = useState(false);

  const [passwords, setPasswords] = useState({
    current_password: "",
    new_password: "",
  });
  const [savingPassword, setSavingPassword] = useState(false);

  const handleProfileSave = async (e) => {
    e.preventDefault();
    setSavingProfile(true);
    try {
      const { data } = await api.put("/auth/profile", profile);
      updateUserLocal(data);
      toast.success("Profile updated successfully.");
    } catch (err) {
      toast.error(extractErrorMessage(err, "Failed to update profile."));
    } finally {
      setSavingProfile(false);
    }
  };

  const handlePasswordChange = async (e) => {
    e.preventDefault();
    if (passwords.new_password.length < 8) {
      toast.error("New password must be at least 8 characters long.");
      return;
    }
    setSavingPassword(true);
    try {
      await api.put("/auth/password", passwords);
      setPasswords({ current_password: "", new_password: "" });
      toast.success("Password updated securely.");
    } catch (err) {
      toast.error(extractErrorMessage(err, "Could not change password."));
    } finally {
      setSavingPassword(false);
    }
  };

  return (
    <div className="space-y-6 max-w-4xl animate-fade-up">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Profile &amp; Account Settings</h1>
        <p className="text-sm text-slate-500 mt-1">
          Manage your career preferences, headline, and account security.
        </p>
      </div>

      <Card>
        <CardHeader
          title="Personal & Career Profile"
          subtitle={`Signed in as ${user?.email}`}
          action={<UserCheck className="h-5 w-5 text-indigo-600" />}
        />

        <form onSubmit={handleProfileSave} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">Full Name</label>
              <input
                type="text"
                required
                value={profile.full_name}
                onChange={(e) => setProfile((p) => ({ ...p, full_name: e.target.value }))}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 focus:border-indigo-500 outline-none"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Professional Headline
              </label>
              <input
                type="text"
                value={profile.headline}
                onChange={(e) => setProfile((p) => ({ ...p, headline: e.target.value }))}
                placeholder="e.g., CS Grad | Backend & ML Enthusiast"
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 focus:border-indigo-500 outline-none"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Target Role
              </label>
              <input
                type="text"
                value={profile.target_role}
                onChange={(e) => setProfile((p) => ({ ...p, target_role: e.target.value }))}
                placeholder="e.g., Python Developer"
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 focus:border-indigo-500 outline-none"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Experience Level
              </label>
              <select
                value={profile.experience_level}
                onChange={(e) => setProfile((p) => ({ ...p, experience_level: e.target.value }))}
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 bg-white focus:border-indigo-500 outline-none"
              >
                <option>Student / Fresher</option>
                <option>Intern / Entry-Level (0–1 yr)</option>
                <option>Junior (1–3 yrs)</option>
                <option>Mid-Level (3–5 yrs)</option>
                <option>Senior (5+ yrs)</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">Location</label>
            <input
              type="text"
              value={profile.location}
              onChange={(e) => setProfile((p) => ({ ...p, location: e.target.value }))}
              placeholder="e.g., Bengaluru, India / Remote"
              className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 focus:border-indigo-500 outline-none"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">Career Bio</label>
            <textarea
              rows={3}
              value={profile.bio}
              onChange={(e) => setProfile((p) => ({ ...p, bio: e.target.value }))}
              placeholder="Briefly describe your academic background, projects, or career goals..."
              className="w-full p-3.5 text-sm rounded-xl border border-slate-200 focus:border-indigo-500 outline-none"
            />
          </div>

          <div className="flex justify-end">
            <Button type="submit" variant="brand" loading={savingProfile}>
              <Save className="h-4 w-4" />
              Save Profile Changes
            </Button>
          </div>
        </form>
      </Card>

      <Card>
        <CardHeader
          title="Security & Password"
          subtitle="Update your password (minimum 8 characters)"
          action={<KeyRound className="h-5 w-5 text-slate-500" />}
        />

        <form onSubmit={handlePasswordChange} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                Current Password
              </label>
              <input
                type="password"
                required
                value={passwords.current_password}
                onChange={(e) =>
                  setPasswords((p) => ({ ...p, current_password: e.target.value }))
                }
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 focus:border-indigo-500 outline-none"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                New Password
              </label>
              <input
                type="password"
                required
                minLength={8}
                value={passwords.new_password}
                onChange={(e) =>
                  setPasswords((p) => ({ ...p, new_password: e.target.value }))
                }
                className="w-full px-3.5 py-2.5 text-sm rounded-xl border border-slate-200 focus:border-indigo-500 outline-none"
              />
            </div>
          </div>
          <div className="flex justify-end">
            <Button type="submit" variant="secondary" loading={savingPassword}>
              Update Password
            </Button>
          </div>
        </form>
      </Card>
    </div>
  );
}
