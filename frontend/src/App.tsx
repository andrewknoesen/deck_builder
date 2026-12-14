import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { DeckList } from "./pages/DeckList";
import { DeckBuilder } from "./pages/DeckBuilder";
import { LandingPage } from "./pages/LandingPage";
import { Collection } from "./pages/Collection";
import { AgentChat } from "./pages/AgentChat";
import { Goldfish } from "./pages/Goldfish";
import { GoldfishSessionPage } from "./pages/GoldfishSessionPage";
import { Tags } from "./pages/Tags";
import { ThemeProvider, CssBaseline } from "@mui/material";
import { theme } from "./theme";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MainLayout } from "./components/Layout/MainLayout";
import { CardHoverProvider } from "./context/CardHoverContext";
import { CardHoverPreview } from "./components/CardHoverPreview";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false, // Prevent jarring refetches
      staleTime: 1000 * 60 * 5, // Data is fresh for 5 minutes
    },
  },
});

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <QueryClientProvider client={queryClient}>
        <AuthProvider>
          <CardHoverProvider>
            <Router>
              <MainLayout>
                <Routes>
                  <Route path="/" element={<LandingPage />} />
                  <Route path="/collection" element={<Collection />} />
                  <Route path="/decks" element={<DeckList />} />
                  <Route path="/decks/:deckId" element={<DeckBuilder />} />
                  <Route path="/decks/new" element={<DeckBuilder />} />
                  <Route path="/agents" element={<AgentChat />} />
                  <Route path="/goldfish" element={<Goldfish />} />
                  <Route path="/goldfish/:sessionId" element={<GoldfishSessionPage />} />
                  <Route path="/tags" element={<Tags />} />
                </Routes>
                <CardHoverPreview />
              </MainLayout>
            </Router>
          </CardHoverProvider>
        </AuthProvider>
      </QueryClientProvider>
    </ThemeProvider>
  );
}

export default App;
