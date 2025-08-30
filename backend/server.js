import express from "express";
import "dotenv/config";
import { clerkMiddleware, getAuth } from "@clerk/express";
import { verifyWebhook } from "@clerk/express/webhooks";

const app = express();

app.use(clerkMiddleware());

app.get("/webhook", (req, res) => {
    try {
        const evt = verifyWebhook(req);
        console.log("Webhook event received:", evt);
        res.status(200).send("Webhook received");
    } catch (error) {
        console.error("Error verifying webhook:", error);
        res.status(400).send("Invalid webhook");
        return;
    }
});

app.listen(3000, () => {
    console.log("Server is running on http://localhost:3000");
});