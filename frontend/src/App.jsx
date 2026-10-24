import { lazy, Suspense } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AppProvider, useApp } from "./context/AppContext";
import { I18nProvider } from "./i18n/I18nProvider";
import { VoiceProvider } from "./voice/VoiceProvider";
import NotificationWatcher from "./notifications/NotificationWatcher";
import Landing from "./pages/Landing";
import GetStarted from "./pages/GetStarted";
import VerifyOtp from "./pages/VerifyOtp";
import PinEntry from "./pages/PinEntry";

// Signed-in pages load on demand to keep the first download small on slow networks.
const Onboarding = lazy(() => import("./pages/Onboarding"));
const Dashboard = lazy(() => import("./pages/Dashboard"));
const Scan = lazy(() => import("./pages/Scan"));
const Analyzing = lazy(() => import("./pages/Analyzing"));
const Result = lazy(() => import("./pages/Result"));
const History = lazy(() => import("./pages/History"));
const More = lazy(() => import("./pages/More"));
const Market = lazy(() => import("./pages/Market"));
const Weather = lazy(() => import("./pages/Weather"));
const FarmDiary = lazy(() => import("./pages/FarmDiary"));
const Pests = lazy(() => import("./pages/Pests"));
const Schemes = lazy(() => import("./pages/Schemes"));
const Claims = lazy(() => import("./pages/Claims"));
const ClaimDetail = lazy(() => import("./pages/ClaimDetail"));
const ExpertReview = lazy(() => import("./pages/ExpertReview"));
const Credits = lazy(() => import("./pages/Credits"));
const Calendar = lazy(() => import("./pages/Calendar"));
const Community = lazy(() => import("./pages/Community"));
const CommunityPost = lazy(() => import("./pages/CommunityPost"));
const Help = lazy(() => import("./pages/Help"));
const NewComplaint = lazy(() => import("./pages/NewComplaint"));
const ComplaintDetail = lazy(() => import("./pages/ComplaintDetail"));
const Sahayak = lazy(() => import("./pages/Sahayak"));
const Yield = lazy(() => import("./pages/Yield"));
const Notifications = lazy(() => import("./pages/Notifications"));
const Bulletin = lazy(() => import("./pages/Bulletin"));
const Outbreaks = lazy(() => import("./pages/Outbreaks"));
const LabelCheck = lazy(() => import("./pages/LabelCheck"));
const Moderate = lazy(() => import("./pages/Moderate"));
const SymptomCheck = lazy(() => import("./pages/SymptomCheck"));
const Sell = lazy(() => import("./pages/Sell"));

function RequireAuth({ children }) {
  const { userId } = useApp();
  if (!userId) return <Navigate to="/get-started" replace />;
  return children;
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/get-started" element={<GetStarted />} />
      <Route path="/verify-otp" element={<VerifyOtp />} />
      <Route path="/pin" element={<PinEntry />} />
      <Route
        path="/onboarding"
        element={
          <RequireAuth>
            <Onboarding />
          </RequireAuth>
        }
      />
      <Route
        path="/profile"
        element={
          <RequireAuth>
            <Onboarding editing />
          </RequireAuth>
        }
      />
      <Route
        path="/dashboard"
        element={
          <RequireAuth>
            <Dashboard />
          </RequireAuth>
        }
      />
      <Route
        path="/scan"
        element={
          <RequireAuth>
            <Scan />
          </RequireAuth>
        }
      />
      <Route
        path="/analyzing"
        element={
          <RequireAuth>
            <Analyzing />
          </RequireAuth>
        }
      />
      <Route
        path="/result"
        element={
          <RequireAuth>
            <Result />
          </RequireAuth>
        }
      />
      <Route
        path="/history"
        element={
          <RequireAuth>
            <History />
          </RequireAuth>
        }
      />
      <Route
        path="/more"
        element={
          <RequireAuth>
            <More />
          </RequireAuth>
        }
      />
      <Route
        path="/market"
        element={
          <RequireAuth>
            <Market />
          </RequireAuth>
        }
      />
      <Route
        path="/weather"
        element={
          <RequireAuth>
            <Weather />
          </RequireAuth>
        }
      />
      <Route
        path="/diary"
        element={
          <RequireAuth>
            <FarmDiary />
          </RequireAuth>
        }
      />
      <Route
        path="/pests"
        element={
          <RequireAuth>
            <Pests />
          </RequireAuth>
        }
      />
      <Route
        path="/schemes"
        element={
          <RequireAuth>
            <Schemes />
          </RequireAuth>
        }
      />
      <Route
        path="/claim"
        element={
          <RequireAuth>
            <Claims />
          </RequireAuth>
        }
      />
      <Route
        path="/claim/:claimId"
        element={
          <RequireAuth>
            <ClaimDetail />
          </RequireAuth>
        }
      />
      <Route
        path="/calendar"
        element={
          <RequireAuth>
            <Calendar />
          </RequireAuth>
        }
      />
      <Route
        path="/community"
        element={
          <RequireAuth>
            <Community />
          </RequireAuth>
        }
      />
      <Route
        path="/community/:postId"
        element={
          <RequireAuth>
            <CommunityPost />
          </RequireAuth>
        }
      />
      <Route
        path="/symptoms"
        element={
          <RequireAuth>
            <SymptomCheck />
          </RequireAuth>
        }
      />
      <Route
        path="/label-check"
        element={
          <RequireAuth>
            <LabelCheck />
          </RequireAuth>
        }
      />
      <Route
        path="/outbreaks"
        element={
          <RequireAuth>
            <Outbreaks />
          </RequireAuth>
        }
      />
      <Route
        path="/bulletin"
        element={
          <RequireAuth>
            <Bulletin />
          </RequireAuth>
        }
      />
      <Route
        path="/notifications"
        element={
          <RequireAuth>
            <Notifications />
          </RequireAuth>
        }
      />
      <Route
        path="/yield"
        element={
          <RequireAuth>
            <Yield />
          </RequireAuth>
        }
      />
      <Route
        path="/sell"
        element={
          <RequireAuth>
            <Sell />
          </RequireAuth>
        }
      />
      <Route
        path="/assistant"
        element={
          <RequireAuth>
            <Sahayak />
          </RequireAuth>
        }
      />
      <Route
        path="/help"
        element={
          <RequireAuth>
            <Help />
          </RequireAuth>
        }
      />
      <Route
        path="/complaints/new"
        element={
          <RequireAuth>
            <NewComplaint />
          </RequireAuth>
        }
      />
      <Route
        path="/complaints/:complaintId"
        element={
          <RequireAuth>
            <ComplaintDetail />
          </RequireAuth>
        }
      />
      {/* KVK experts: protected by EXPERT_ACCESS_CODE, not a farmer login */}
      <Route path="/expert" element={<ExpertReview />} />
      <Route path="/moderate" element={<Moderate />} />
      <Route path="/credits" element={<Credits />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default function App() {
  return (
    <I18nProvider>
      <AppProvider>
        <BrowserRouter>
          <VoiceProvider>
            <NotificationWatcher />
            <Suspense fallback={<div className="min-h-screen bg-cotton-50" />}>
              <AppRoutes />
            </Suspense>
          </VoiceProvider>
        </BrowserRouter>
      </AppProvider>
    </I18nProvider>
  );
}
