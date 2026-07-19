import { Button } from "@/components/ui/button";
import { motion } from "framer-motion";
import { ArrowRight, CheckCircle, Shield, Zap, FileText, BarChart3, Brain, Lock } from "lucide-react";
import { useLocation } from "wouter";
import Navbar from "@/components/Navbar";
import Footer from "@/components/Footer";
import DashboardPreviewMock from "@/components/DashboardPreviewMock";
import WorkflowDiagramMock from "@/components/WorkflowDiagramMock";

export default function Landing() {
  const [, setLocation] = useLocation();

  const fadeInUp = {
    initial: { opacity: 0, y: 20 },
    animate: { opacity: 1, y: 0 },
    transition: { duration: 0.6 },
  };

  const containerVariants = {
    animate: {
      transition: {
        staggerChildren: 0.1,
        delayChildren: 0.2,
      },
    },
  };

  return (
    <div className="min-h-screen bg-white">
      <Navbar />

      {/* Hero Section */}
      <section className="relative pt-32 pb-20 px-4 md:px-8 lg:px-16 overflow-hidden">
        <div className="max-w-7xl mx-auto">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
            {/* Left: Headline & CTA */}
            <motion.div
              variants={containerVariants}
              initial="initial"
              animate="animate"
              className="space-y-8"
            >
              <motion.h1
                variants={fadeInUp}
                className="text-5xl md:text-6xl font-bold text-foreground leading-tight"
              >
                Verify Before You Trust.
              </motion.h1>

              <motion.p
                variants={fadeInUp}
                className="text-xl text-muted-foreground leading-relaxed max-w-md"
              >
                Analyze contracts, detect scams, verify businesses, and understand legal documents using autonomous AI agents.
              </motion.p>

              <motion.div
                variants={fadeInUp}
                className="flex flex-col sm:flex-row gap-4"
              >
                <Button
                  size="lg"
                  className="bg-primary hover:bg-primary/90 text-primary-foreground"
                  onClick={() => setLocation("/signup")}
                >
                  Start Free
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Button>
                <Button
                  size="lg"
                  variant="outline"
                  className="border-2"
                >
                  Watch Demo
                </Button>
              </motion.div>

              <motion.div
                variants={fadeInUp}
                className="flex items-center gap-2 text-sm text-muted-foreground"
              >
                <CheckCircle className="h-5 w-5 text-primary" />
                <span>No credit card required. Free tier includes 5 analyses.</span>
              </motion.div>
            </motion.div>

            {/* Right: Dashboard Preview */}
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.8, delay: 0.3 }}
              className="relative"
            >
              <div className="rounded-xl overflow-hidden shadow-premium-lg border border-border">
                <DashboardPreviewMock />
              </div>
              <div className="absolute -bottom-4 -right-4 w-32 h-32 bg-primary/10 rounded-full blur-3xl" />
            </motion.div>
          </div>
        </div>
      </section>

      {/* Trusted By Section */}
      <section className="py-16 px-4 md:px-8 bg-secondary/30">
        <div className="max-w-7xl mx-auto">
          <motion.p
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            transition={{ duration: 0.6 }}
            className="text-center text-sm font-semibold text-muted-foreground mb-8 uppercase tracking-wide"
          >
            Trusted by leading companies
          </motion.p>
          <motion.div
            variants={containerVariants}
            initial="initial"
            whileInView="animate"
            viewport={{ once: true }}
            className="grid grid-cols-2 md:grid-cols-5 gap-8 items-center justify-items-center"
          >
            {["NovaTech", "PixelWorks", "BrightLabs", "FinCore", "Asterix"].map((company) => (
              <motion.div
                key={company}
                variants={fadeInUp}
                className="text-lg font-semibold text-muted-foreground hover:text-foreground transition-colors"
              >
                {company}
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* Problem Section */}
      <section className="py-20 px-4 md:px-8">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl md:text-5xl font-bold text-foreground mb-4">
              The Problem
            </h2>
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
              Every day, people and businesses face critical risks they can't see coming.
            </p>
          </motion.div>

          <motion.div
            variants={containerVariants}
            initial="initial"
            whileInView="animate"
            viewport={{ once: true }}
            className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6"
          >
            {[
              { icon: FileText, title: "Risky Contracts", desc: "People sign contracts without understanding hidden clauses" },
              { icon: Shield, title: "Business Scams", desc: "Businesses get scammed by fraudulent partners" },
              { icon: Zap, title: "Fake Websites", desc: "Fake websites steal money and personal data" },
              { icon: Brain, title: "Legal Complexity", desc: "Legal documents are too complex to understand" },
            ].map((item, idx) => (
              <motion.div
                key={idx}
                variants={fadeInUp}
                className="p-6 rounded-lg border border-border hover:border-primary/30 hover:shadow-premium transition-all"
              >
                <item.icon className="h-8 w-8 text-primary mb-4" />
                <h3 className="font-semibold text-foreground mb-2">{item.title}</h3>
                <p className="text-sm text-muted-foreground">{item.desc}</p>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* Solution Section */}
      <section className="py-20 px-4 md:px-8 bg-secondary/30">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl md:text-5xl font-bold text-foreground mb-4">
              How VeriLex AI Works
            </h2>
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
              Our autonomous AI agents analyze and verify in seconds.
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            transition={{ duration: 0.8 }}
            className="max-w-4xl mx-auto"
          >
            <WorkflowDiagramMock />
          </motion.div>
        </div>
      </section>

      {/* AI Agents Section */}
      <section className="py-20 px-4 md:px-8">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl md:text-5xl font-bold text-foreground mb-4">
              Powered by AI Agents
            </h2>
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
              Specialized autonomous agents for every verification need.
            </p>
          </motion.div>

          <motion.div
            variants={containerVariants}
            initial="initial"
            whileInView="animate"
            viewport={{ once: true }}
            className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
          >
            {[
              { title: "Contract Intelligence Agent", desc: "Analyzes contracts for risks and hidden clauses" },
              { title: "Scam Detection Agent", desc: "Identifies fraudulent patterns and schemes" },
              { title: "Business Verification Agent", desc: "Verifies business legitimacy and trust scores" },
              { title: "Legal Assistant Agent", desc: "Explains complex legal terms and concepts" },
              { title: "Document Intelligence Agent", desc: "Extracts and analyzes document content" },
              { title: "Report Generator Agent", desc: "Creates detailed, explainable AI reports" },
            ].map((agent, idx) => (
              <motion.div
                key={idx}
                variants={fadeInUp}
                className="p-6 rounded-lg border border-border accent-line-left hover:shadow-premium transition-all group"
              >
                <div className="w-10 h-10 rounded-lg bg-primary/10 group-hover:bg-primary/20 transition-colors mb-4" />
                <h3 className="font-semibold text-foreground mb-2">{agent.title}</h3>
                <p className="text-sm text-muted-foreground">{agent.desc}</p>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 px-4 md:px-8 bg-secondary/30">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl md:text-5xl font-bold text-foreground mb-4">
              Powerful Features
            </h2>
          </motion.div>

          <motion.div
            variants={containerVariants}
            initial="initial"
            whileInView="animate"
            viewport={{ once: true }}
            className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6"
          >
            {[
              "Risk Score",
              "Clause Detection",
              "Business Verification",
              "OCR",
              "Explainable AI",
              "AI Reports",
              "PDF Export",
              "Multi-Agent Workflow",
            ].map((feature, idx) => (
              <motion.div
                key={idx}
                variants={fadeInUp}
                className="p-6 rounded-lg border border-border hover:border-primary/30 hover:shadow-premium transition-all flex items-center gap-3"
              >
                <CheckCircle className="h-5 w-5 text-primary flex-shrink-0" />
                <span className="font-medium text-foreground">{feature}</span>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* Testimonials Section */}
      <section className="py-20 px-4 md:px-8">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl md:text-5xl font-bold text-foreground mb-4">
              What Users Say
            </h2>
          </motion.div>

          <motion.div
            variants={containerVariants}
            initial="initial"
            whileInView="animate"
            viewport={{ once: true }}
            className="grid grid-cols-1 md:grid-cols-3 gap-8"
          >
            {[
              {
                quote: "VeriLex AI saved us from signing a contract with hidden liability clauses. Incredible value.",
                author: "Sarah Chen",
                role: "Founder, TechStartup",
              },
              {
                quote: "The scam detection caught a fraudulent vendor before we lost $50K. Best investment ever.",
                author: "Michael Torres",
                role: "CFO, FinCore",
              },
              {
                quote: "Finally, a tool that makes legal documents understandable. Our team uses it daily.",
                author: "Emma Rodriguez",
                role: "Legal Director, BrightLabs",
              },
            ].map((testimonial, idx) => (
              <motion.div
                key={idx}
                variants={fadeInUp}
                className="p-8 rounded-lg border border-border bg-secondary/50 hover:shadow-premium transition-all"
              >
                <p className="text-foreground mb-6 italic">"{testimonial.quote}"</p>
                <div>
                  <p className="font-semibold text-foreground">{testimonial.author}</p>
                  <p className="text-sm text-muted-foreground">{testimonial.role}</p>
                </div>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* Pricing Section */}
      <section className="py-20 px-4 md:px-8 bg-secondary/30">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl md:text-5xl font-bold text-foreground mb-4">
              Simple Pricing
            </h2>
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
              Choose the plan that fits your needs.
            </p>
          </motion.div>

          <motion.div
            variants={containerVariants}
            initial="initial"
            whileInView="animate"
            viewport={{ once: true }}
            className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto"
          >
            {[
              {
                name: "Free",
                price: "$0",
                desc: "Get started",
                features: ["5 analyses/month", "Basic risk scoring", "Email support"],
                id: "free",
              },
              {
                name: "Pro",
                price: "$99",
                desc: "Per month",
                features: ["Unlimited analyses", "Advanced risk scoring", "API access", "Priority support"],
                highlighted: true,
                id: "pro",
              },
              {
                name: "Enterprise",
                price: "Custom",
                desc: "Contact sales",
                features: ["Custom workflows", "Dedicated support", "SLA guarantee", "On-premise option"],
                id: "enterprise",
              },
            ].map((plan, idx) => (
              <motion.div
                key={idx}
                variants={fadeInUp}
                className={`p-8 rounded-lg border transition-all ${
                  plan.highlighted
                    ? "border-primary bg-primary/5 shadow-premium-lg scale-105"
                    : "border-border hover:shadow-premium"
                }`}
              >
                <h3 className="text-2xl font-bold text-foreground mb-2">{plan.name}</h3>
                <p className="text-4xl font-bold text-primary mb-1">{plan.price}</p>
                <p className="text-sm text-muted-foreground mb-6">{plan.desc}</p>
                <ul className="space-y-3 mb-8">
                  {plan.features.map((feature, fidx) => (
                    <li key={fidx} className="flex items-center gap-2 text-sm text-foreground">
                      <CheckCircle className="h-4 w-4 text-primary flex-shrink-0" />
                      {feature}
                    </li>
                  ))}
                </ul>
                <Button
                  className="w-full"
                  variant={plan.highlighted ? "default" : "outline"}
                  onClick={() => setLocation(`/signup?plan=${plan.id}`)}
                >
                  Get Started
                </Button>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* FAQ Section */}
      <section className="py-20 px-4 md:px-8">
        <div className="max-w-3xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            transition={{ duration: 0.6 }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl md:text-5xl font-bold text-foreground mb-4">
              Frequently Asked Questions
            </h2>
          </motion.div>

          <motion.div
            variants={containerVariants}
            initial="initial"
            whileInView="animate"
            viewport={{ once: true }}
            className="space-y-4"
          >
            {[
              {
                q: "Can AI replace lawyers?",
                a: "No, VeriLex AI is designed to augment legal professionals, not replace them. It helps identify risks and explains documents, but human judgment is essential for legal decisions.",
              },
              {
                q: "Is my data secure?",
                a: "Yes. We use enterprise-grade encryption, comply with GDPR and SOC 2, and never share your data with third parties. Your documents are processed securely and deleted after analysis.",
              },
              {
                q: "What document formats are supported?",
                a: "We support PDF, DOCX, TXT, and images (JPG, PNG). You can also paste text directly into the platform.",
              },
            ].map((faq, idx) => (
              <motion.div
                key={idx}
                variants={fadeInUp}
                className="p-6 rounded-lg border border-border hover:shadow-premium transition-all"
              >
                <h3 className="font-semibold text-foreground mb-2">{faq.q}</h3>
                <p className="text-muted-foreground">{faq.a}</p>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-4 md:px-8 bg-gradient-to-r from-foreground to-foreground/80">
        <div className="max-w-4xl mx-auto text-center">
          <motion.h2
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-4xl md:text-5xl font-bold text-white mb-6"
          >
            Ready to Verify Before You Trust?
          </motion.h2>
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.1 }}
            className="text-xl text-white/80 mb-8 max-w-2xl mx-auto"
          >
            Start with our free tier. No credit card required.
          </motion.p>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
          >
            <Button
              size="lg"
              className="bg-white text-foreground hover:bg-white/90"
              onClick={() => setLocation("/signup")}
            >
              Start Free
              <ArrowRight className="ml-2 h-5 w-5" />
            </Button>
          </motion.div>
        </div>
      </section>

      <Footer />
    </div>
  );
}
