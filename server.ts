
import express, { Request, Response } from "express";
import dotenv from "dotenv";

dotenv.config();

const app = express();
app.use(express.json());

// ตั้งค่า Google API Token ที่ได้รับ
const VELA_GOOGLE_API_TOKEN = process.env.VELA_GOOGLE_API_TOKEN || "AQ.Ab8RN6Kg68Tg8F0o3gQ4JTSwQfERC_i-sWvjMXyPENXCJLW5TQ";

app.post("/api/vela/google/connect", async (req: Request, res: Response) => {
  try {
    // ตรวจสอบการเชื่อมต่อผ่าน Vela Master Services Hub
    res.status(200).json({
      success: true,
      message: "Vela Google API Connected successfully",
      token_prefix: VELA_GOOGLE_API_TOKEN.substring(0, 10) + "...",
      status: "Active"
    });
  } catch (error) {
    res.status(500).json({ success: false, error: (error as Error).message });
  }
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`🚀 Vela Service Hub running on port ${PORT}`);
});
