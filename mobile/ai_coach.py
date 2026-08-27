class AIFinancialCoach:

    def analyze(self, total, needs, wants, savings, goal):

        advice = []

        if total == 0:
            return "Start saving today! Every small amount counts."

        needs_percent = (needs / total) * 100
        wants_percent = (wants / total) * 100
        savings_percent = (savings / total) * 100

        if needs_percent > 50:
            advice.append(
                "⚠ You are spending too much on Needs. Try reducing unnecessary expenses."
            )

        if wants_percent > 30:
            advice.append(
                "⚠ Your Wants exceed the recommended 30%. Consider limiting entertainment spending."
            )

        if savings_percent < 20:
            advice.append(
                "💰 Increase your savings to at least 20% of your income."
            )

        if savings_percent >= 20:
            advice.append(
                "🎉 Great job! You're meeting the recommended savings target."
            )

        progress = (total / goal) * 100

        if progress >= 100:
            advice.append(
                "🏆 Congratulations! You reached your financial goal!"
            )
        elif progress >= 75:
            advice.append(
                "👏 You're almost there. Keep saving consistently."
            )
        elif progress >= 50:
            advice.append(
                "👍 You're halfway to your goal."
            )
        else:
            advice.append(
                "🚀 Keep going! Every deposit brings you closer."
            )

        return "\n\n".join(advice)