import Logo from "@/components/Logo";
import { motion } from "framer-motion";
import { useLocation } from "wouter";
import { useState } from "react";
import { useAuth } from "@/contexts/AuthContext";
import {
  Menu,
  X,
  FileText,
  AlertCircle,
  CheckCircle,
  MessageSquare,
  Image,
  BarChart3,
  Settings,
  LogOut,
} from "lucide-react";
import { Button } from "@/components/ui/button";

interface DashboardLayoutProps {
  children: React.ReactNode;
}

export default function DashboardLayout({ children }: DashboardLayoutProps) {
  const [, setLocation] = useLocation();
  const { user, logout } = useAuth();
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const navItems = [
    { icon: BarChart3, label: "Overview", path: "/dashboard" },
    { icon: FileText, label: "Contract Intelligence", path: "/dashboard/contracts" },
    { icon: AlertCircle, label: "Scam Detection", path: "/dashboard/scam-detection" },
    { icon: CheckCircle, label: "Business Verification", path: "/dashboard/business-verification" },
    { icon: MessageSquare, label: "Legal Assistant", path: "/dashboard/legal-assistant" },
    { icon: Image, label: "Document Intelligence", path: "/dashboard/document-intelligence" },
    { icon: BarChart3, label: "Reports", path: "/dashboard/reports" },
  ];

  return (
    <div className="min-h-screen bg-secondary/30 flex">
      {/* Sidebar */}
      <motion.aside
        animate={{ width: sidebarOpen ? 280 : 80 }}
        transition={{ duration: 0.3 }}
        className="bg-white border-r border-border fixed left-0 top-0 h-screen overflow-y-auto"
      >
        <div className="p-6 flex items-center justify-between border-b border-border">
          {sidebarOpen && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.3 }}
              className="flex items-center gap-3"
            >
              <Logo showText={false} />
              <span className="font-bold text-foreground">VeriLex</span>
            </motion.div>
          )}
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="p-2 hover:bg-secondary rounded-lg transition-colors"
          >
            {sidebarOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>

        {/* Navigation */}
        <nav className="p-4 space-y-2">
          {navItems.map((item) => (
            <motion.button
              key={item.path}
              whileHover={{ x: 4 }}
              onClick={() => setLocation(item.path)}
              className="w-full flex items-center gap-4 px-4 py-3 rounded-lg text-muted-foreground hover:text-foreground hover:bg-secondary transition-all"
            >
              <item.icon className="h-5 w-5 flex-shrink-0" />
              {sidebarOpen && <span className="text-sm font-medium">{item.label}</span>}
            </motion.button>
          ))}
        </nav>

        {/* Bottom Section */}
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-border bg-white">
          {sidebarOpen && user && (
            <div className="px-4 pb-3 mb-1">
              <p className="text-sm font-medium text-foreground truncate">
                {user.full_name || user.username}
              </p>
              <p className="text-xs text-muted-foreground truncate">{user.email}</p>
            </div>
          )}

          <motion.button
            whileHover={{ x: 4 }}
            onClick={() => setLocation("/dashboard/settings")}
            className="w-full flex items-center gap-4 px-4 py-3 rounded-lg text-muted-foreground hover:text-foreground hover:bg-secondary transition-all mb-2"
          >
            <Settings className="h-5 w-5 flex-shrink-0" />
            {sidebarOpen && <span className="text-sm font-medium">Settings</span>}
          </motion.button>

          <motion.button
            whileHover={{ x: 4 }}
            onClick={logout}
            className="w-full flex items-center gap-4 px-4 py-3 rounded-lg text-muted-foreground hover:text-destructive hover:bg-destructive/5 transition-all"
          >
            <LogOut className="h-5 w-5 flex-shrink-0" />
            {sidebarOpen && <span className="text-sm font-medium">Logout</span>}
          </motion.button>
        </div>
      </motion.aside>

      {/* Main Content */}
      <motion.main
        animate={{ marginLeft: sidebarOpen ? 280 : 80 }}
        transition={{ duration: 0.3 }}
        className="flex-1 p-8 overflow-auto"
      >
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          {children}
        </motion.div>
      </motion.main>
    </div>
  );
}
