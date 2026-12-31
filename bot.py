Act as an expert full-stack web developer and UI/UX designer. Build a complete, modern, mobile-first Telegram Mini App (Web App) for a Reward & Micro-Task Earning Platform with a full Admin Panel. Use a sleek, premium dark-mode design (Tailwind CSS, Lucide icons, smooth animations) optimized for Telegram mobile screens.

### User Panel Features:
1. **Home & Dashboard:** Display user profile, current balance in "Review Currency" (customizable symbol/name, e.g., RCV or Coins), total earned, and quick action cards.
2. **Timer Tasks:** List of tasks created by the admin with reward amount and countdown timer.
3. **Spin Wheel (স্কিন/স্পিন):** An interactive lucky spin wheel to earn random reward currency.
4. **Watch Video Ads:** Dedicated section to watch video ads and claim rewards.
5. **Referral System:** Unique referral link for each user, copy button, total referred count, and referral commission earned.
6. **Withdraw Section:** Users can request withdrawals via **bKash**, **Nagad**, and **USDT (TRC20/BEP20)**. Include fields for wallet/phone number, amount, and withdrawal history/status (Pending/Approved/Rejected).
7. **Mandatory 10-Second Ad Gate (Crucial):** Before starting ANY task (Timer Task, Spin, or Video Ad), show a mandatory Ad Modal with a **10-second countdown timer**.
   - If the user closes, minimizes, or switches away from the ad/tab before the timer hits 0, the countdown MUST pause/reset and the task MUST NOT start or give a reward.
   - Only after the full 10 seconds finish does the "Continue to Task" button unlock.

### Admin Panel Features (Protected Login):
1. **Strict Login Authentication:** 
   - Username: `demo`
   - Password: `123456`
   - Only these exact credentials should allow access to the Admin Panel.
2. **Task Management:** Create, edit, and delete Timer Tasks (title, link, timer duration in seconds, reward balance).
3. **Reward & Commission Settings:** Dynamically set the referral commission percentage/amount, spin wheel reward values, and video ad reward balance.
4. **Withdrawal Management:** View all user withdrawal requests (bKash, Nagad, USDT) with options to Approve or Reject them.
5. **User Management:** View list of all registered users with their details (ID, name, balance, referrals) and allow the admin to edit a user's balance or status directly.
6. **Ad Code Integration:** Dedicated input boxes for the Admin to paste custom ad network scripts/HTML codes for **Social Bar** and **Pop-up / Popunder Bar**. Saved codes should automatically inject and render on the User Panel.

### Technical & Output Requirements:
- Provide clean, responsive code (HTML/CSS/JavaScript or React with localStorage/state persistence so it can be tested immediately, plus clear instructions for connecting to a backend/Telegram Bot).
- Make sure both User Panel and Admin Panel are easily accessible (with a login screen for Admin).
- Include realistic sample data so the UI looks complete right away.
