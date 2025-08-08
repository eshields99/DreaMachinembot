import express from "express";
import { fileURLToPath } from "url";
import { dirname, join } from "path";
import { registerRoutes } from "./routes.js";

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

const app = express();
app.use(express.json());
app.use(express.static(join(__dirname, "../client/dist")));

// Register API routes
registerRoutes(app).then(() => {
  console.log("Routes registered successfully");
}).catch(console.error);

// Serve React app for all other routes
app.get("*", (req, res) => {
  res.sendFile(join(__dirname, "../client/dist", "index.html"));
});

const port = parseInt(process.env.PORT || '5000');
app.listen(port, "0.0.0.0", () => {
  console.log(`Dream Machine server running on port ${port}`);
});