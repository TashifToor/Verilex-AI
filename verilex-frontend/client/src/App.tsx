import { Toaster } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import NotFound from "@/pages/NotFound";
import { Route, Switch } from "wouter";
import ErrorBoundary from "./components/ErrorBoundary";
import { ThemeProvider } from "./contexts/ThemeContext";
import { AuthProvider } from "./contexts/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import Landing from "./pages/Landing";
import SignIn from "./pages/SignIn";
import SignUp from "./pages/SignUp";
import Dashboard from "./pages/Dashboard";
import ContractIntelligence from "./pages/dashboard/ContractIntelligence";
import ScamDetection from "./pages/dashboard/ScamDetection";
import BusinessVerification from "./pages/dashboard/BusinessVerification";
import LegalAssistant from "./pages/dashboard/LegalAssistant";
import DocumentIntelligence from "./pages/dashboard/DocumentIntelligence";
import Reports from "./pages/dashboard/Reports";
import Settings from "./pages/dashboard/Settings";

function Router() {
  return (
    <Switch>
      <Route path={"/"} component={Landing} />
      <Route path={"/signin"} component={SignIn} />
      <Route path={"/signup"} component={SignUp} />
      <Route path={"/dashboard"}>
        <ProtectedRoute>
          <Dashboard />
        </ProtectedRoute>
      </Route>
      <Route path={"/dashboard/contracts"}>
        <ProtectedRoute>
          <ContractIntelligence />
        </ProtectedRoute>
      </Route>
      <Route path={"/dashboard/scam-detection"}>
        <ProtectedRoute>
          <ScamDetection />
        </ProtectedRoute>
      </Route>
      <Route path={"/dashboard/business-verification"}>
        <ProtectedRoute>
          <BusinessVerification />
        </ProtectedRoute>
      </Route>
      <Route path={"/dashboard/legal-assistant"}>
        <ProtectedRoute>
          <LegalAssistant />
        </ProtectedRoute>
      </Route>
      <Route path={"/dashboard/document-intelligence"}>
        <ProtectedRoute>
          <DocumentIntelligence />
        </ProtectedRoute>
      </Route>
      <Route path={"/dashboard/reports"}>
        <ProtectedRoute>
          <Reports />
        </ProtectedRoute>
      </Route>
      <Route path={"/dashboard/settings"}>
        <ProtectedRoute>
          <Settings />
        </ProtectedRoute>
      </Route>
      <Route path={"/404"} component={NotFound} />
      <Route component={NotFound} />
    </Switch>
  );
}

function App() {
  return (
    <ErrorBoundary>
      <ThemeProvider defaultTheme="light">
        <AuthProvider>
          <TooltipProvider>
            <Toaster />
            <Router />
          </TooltipProvider>
        </AuthProvider>
      </ThemeProvider>
    </ErrorBoundary>
  );
}

export default App;
