import { motion } from "framer-motion";
import DashboardLayout from "@/components/DashboardLayout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Switch } from "@/components/ui/switch";
import { Bell, Lock, User, Trash2, Loader2 } from "lucide-react";
import { useEffect, useState } from "react";
import { useAuth } from "@/contexts/AuthContext";
import { usersApi, authApi, settingsApi } from "@/lib/endpoints";
import { apiErrorMessage, humanize } from "@/lib/format";
import { toast } from "sonner";

const PLANS = [
  { id: "free" as const, name: "Free", price: "$0/mo", desc: "5 analyses per month" },
  { id: "pro" as const, name: "Pro", price: "$99/mo", desc: "Unlimited analyses" },
  { id: "enterprise" as const, name: "Enterprise", price: "Custom", desc: "Custom workflows & support" },
];

const NOTIFICATION_OPTIONS = [
  { key: "email_notifications", label: "Email notifications", desc: "Receive updates about your analyses" },
  { key: "risk_alerts", label: "Risk alerts", desc: "Get notified of high-risk findings" },
  { key: "weekly_reports", label: "Weekly reports", desc: "Receive weekly summary reports" },
  { key: "product_updates", label: "Product updates", desc: "Learn about new features" },
];

export default function Settings() {
  const { user, logout, updateUser } = useAuth();
  const [quota, setQuota] = useState<{ plan: string; limit: number | null; used: number | null } | null>(null);
  const [isChangingPlan, setIsChangingPlan] = useState(false);

  // Profile form
  const [profile, setProfile] = useState({ full_name: "", email: "", company: "" });
  const [isSavingProfile, setIsSavingProfile] = useState(false);

  // Password form
  const [passwords, setPasswords] = useState({ current: "", next: "", confirm: "" });
  const [isSavingPassword, setIsSavingPassword] = useState(false);

  // Notifications
  const [notifications, setNotifications] = useState<Record<string, boolean>>({});
  const [isSavingNotifications, setIsSavingNotifications] = useState(false);

  const [isDeletingAccount, setIsDeletingAccount] = useState(false);

  useEffect(() => {
    if (user) {
      setProfile({
        full_name: user.full_name || "",
        email: user.email || "",
        company: (user.company as string) || "",
      });
    }
    settingsApi
      .getNotifications()
      .then((data) => setNotifications(data || {}))
      .catch(() => {
        /* defaults to empty; toggles will still work locally */
      });
    usersApi
      .getStatsOverview()
      .then((data) => setQuota(data?.quota || null))
      .catch(() => {
        /* quota panel just won't show usage numbers */
      });
  }, [user]);

  const handleChangePlan = async (plan: "free" | "pro" | "enterprise") => {
    if (plan === user?.plan) return;
    setIsChangingPlan(true);
    try {
      const updated = await usersApi.updatePlan(plan);
      updateUser(updated);
      toast.success(`Switched to the ${humanize(plan)} plan`);
      const stats = await usersApi.getStatsOverview();
      setQuota(stats?.quota || null);
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not change plan."));
    } finally {
      setIsChangingPlan(false);
    }
  };

  const handleSaveProfile = async () => {
    setIsSavingProfile(true);
    try {
      await usersApi.updateProfile(profile);
      toast.success("Profile updated");
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not update profile."));
    } finally {
      setIsSavingProfile(false);
    }
  };

  const handleChangePassword = async () => {
    if (!passwords.current || !passwords.next) {
      toast.error("Please fill in both password fields.");
      return;
    }
    if (passwords.next !== passwords.confirm) {
      toast.error("New passwords do not match.");
      return;
    }
    setIsSavingPassword(true);
    try {
      await authApi.changePassword({
        current_password: passwords.current,
        new_password: passwords.next,
      });
      toast.success("Password updated");
      setPasswords({ current: "", next: "", confirm: "" });
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not update password."));
    } finally {
      setIsSavingPassword(false);
    }
  };

  const handleToggleNotification = async (key: string, value: boolean) => {
    const updated = { ...notifications, [key]: value };
    setNotifications(updated);
    setIsSavingNotifications(true);
    try {
      await settingsApi.updateNotifications(updated);
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not update notification settings."));
    } finally {
      setIsSavingNotifications(false);
    }
  };

  const handleDeleteAccount = async () => {
    if (!window.confirm("This will deactivate your account. You'll be signed out. Continue?")) return;
    setIsDeletingAccount(true);
    try {
      await usersApi.deleteAccount();
      toast.success("Account deleted");
      logout();
    } catch (err) {
      toast.error(apiErrorMessage(err, "Could not delete account."));
      setIsDeletingAccount(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-8 max-w-2xl">
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.6 }}>
          <h1 className="text-4xl font-bold text-foreground mb-2">Settings</h1>
          <p className="text-muted-foreground">Manage your account and preferences</p>
        </motion.div>

        {/* Account Settings */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.1 }}
          className="bg-white p-8 rounded-lg border border-border"
        >
          <h2 className="text-xl font-bold text-foreground mb-6 flex items-center gap-2">
            <User className="h-5 w-5 text-primary" />
            Account Settings
          </h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-foreground mb-2">Full Name</label>
              <Input
                type="text"
                placeholder="John Doe"
                value={profile.full_name}
                onChange={(e) => setProfile((p) => ({ ...p, full_name: e.target.value }))}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-foreground mb-2">Email</label>
              <Input
                type="email"
                placeholder="john@example.com"
                value={profile.email}
                onChange={(e) => setProfile((p) => ({ ...p, email: e.target.value }))}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-foreground mb-2">Company</label>
              <Input
                type="text"
                placeholder="Your Company"
                value={profile.company}
                onChange={(e) => setProfile((p) => ({ ...p, company: e.target.value }))}
              />
            </div>
            <Button
              onClick={handleSaveProfile}
              disabled={isSavingProfile}
              className="bg-primary hover:bg-primary/90 text-primary-foreground"
            >
              {isSavingProfile ? <Loader2 className="h-4 w-4 animate-spin" /> : "Save Changes"}
            </Button>
          </div>
        </motion.div>

        {/* Security Settings */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="bg-white p-8 rounded-lg border border-border"
        >
          <h2 className="text-xl font-bold text-foreground mb-6 flex items-center gap-2">
            <Lock className="h-5 w-5 text-primary" />
            Security
          </h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-foreground mb-2">Current Password</label>
              <Input
                type="password"
                placeholder="••••••••"
                value={passwords.current}
                onChange={(e) => setPasswords((p) => ({ ...p, current: e.target.value }))}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-foreground mb-2">New Password</label>
              <Input
                type="password"
                placeholder="••••••••"
                value={passwords.next}
                onChange={(e) => setPasswords((p) => ({ ...p, next: e.target.value }))}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-foreground mb-2">Confirm Password</label>
              <Input
                type="password"
                placeholder="••••••••"
                value={passwords.confirm}
                onChange={(e) => setPasswords((p) => ({ ...p, confirm: e.target.value }))}
              />
            </div>
            <Button
              onClick={handleChangePassword}
              disabled={isSavingPassword}
              className="bg-primary hover:bg-primary/90 text-primary-foreground"
            >
              {isSavingPassword ? <Loader2 className="h-4 w-4 animate-spin" /> : "Update Password"}
            </Button>
          </div>
        </motion.div>

        {/* Notifications */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="bg-white p-8 rounded-lg border border-border"
        >
          <h2 className="text-xl font-bold text-foreground mb-6 flex items-center gap-2">
            <Bell className="h-5 w-5 text-primary" />
            Notifications
          </h2>
          <div className="space-y-4">
            {NOTIFICATION_OPTIONS.map((notif) => (
              <div
                key={notif.key}
                className="flex items-center justify-between p-4 rounded-lg border border-border hover:shadow-premium transition-all"
              >
                <div>
                  <p className="font-medium text-foreground">{notif.label}</p>
                  <p className="text-sm text-muted-foreground">{notif.desc}</p>
                </div>
                <Switch
                  checked={notifications[notif.key] ?? false}
                  disabled={isSavingNotifications}
                  onCheckedChange={(checked) => handleToggleNotification(notif.key, checked)}
                />
              </div>
            ))}
          </div>
        </motion.div>

        {/* Billing */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="bg-white p-8 rounded-lg border border-border"
        >
          <h2 className="text-xl font-bold text-foreground mb-2">Billing</h2>
          {quota && quota.plan === "free" && (
            <p className="text-sm text-muted-foreground mb-6">
              {quota.used ?? 0} / {quota.limit ?? 5} analyses used this month
            </p>
          )}
          {quota && quota.plan !== "free" && (
            <p className="text-sm text-muted-foreground mb-6">Unlimited analyses on your current plan</p>
          )}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {PLANS.map((plan) => {
              const isCurrent = user?.plan === plan.id;
              return (
                <div
                  key={plan.id}
                  className={`p-4 rounded-lg border transition-all ${
                    isCurrent ? "border-primary bg-primary/5" : "border-border"
                  }`}
                >
                  <p className="font-semibold text-foreground">{plan.name}</p>
                  <p className="text-2xl font-bold text-primary my-1">{plan.price}</p>
                  <p className="text-sm text-muted-foreground mb-4">{plan.desc}</p>
                  <Button
                    variant={isCurrent ? "outline" : "default"}
                    disabled={isCurrent || isChangingPlan}
                    onClick={() => handleChangePlan(plan.id)}
                    className="w-full"
                  >
                    {isCurrent ? "Current Plan" : isChangingPlan ? <Loader2 className="h-4 w-4 animate-spin" /> : "Switch"}
                  </Button>
                </div>
              );
            })}
          </div>
          <p className="text-xs text-muted-foreground mt-4">
            Demo mode — plan switching here doesn't charge a card, it just updates your account for testing.
          </p>
        </motion.div>

        {/* Danger Zone */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.5 }}
          className="bg-destructive/5 p-8 rounded-lg border border-destructive/20"
        >
          <h2 className="text-xl font-bold text-foreground mb-6 flex items-center gap-2">
            <Trash2 className="h-5 w-5 text-destructive" />
            Danger Zone
          </h2>
          <div className="space-y-4">
            <div className="p-4 rounded-lg bg-white border border-destructive/20">
              <p className="font-medium text-foreground mb-2">Delete Account</p>
              <p className="text-sm text-muted-foreground mb-4">
                Permanently delete your account and all associated data
              </p>
              <Button
                variant="outline"
                disabled={isDeletingAccount}
                onClick={handleDeleteAccount}
                className="text-destructive border-destructive hover:bg-destructive/10"
              >
                {isDeletingAccount ? <Loader2 className="h-4 w-4 animate-spin" /> : "Delete Account"}
              </Button>
            </div>
          </div>
        </motion.div>
      </div>
    </DashboardLayout>
  );
}
