document.addEventListener("DOMContentLoaded", function () {
  const form = document.getElementById("applicationForm");
  const resultDiv = document.getElementById("result");
  const historyDiv = document.getElementById("history-list");

  // Load history on page load
  loadHistory();

  form.addEventListener("submit", async function (e) {
    e.preventDefault();

    // Show loading state
    resultDiv.innerHTML =
      '<div class="loading">Evaluating application...</div>';

    // Collect form data
    const formData = new FormData(form);
    const application = {};

    for (let [key, value] of formData.entries()) {
      if (key === "has_payment_remarks") {
        application[key] = true;
      } else if (
        [
          "application_id",
          "age",
          "gross_income_annual",
          "total_sum_debt",
          "housing_cost_monthly",
          "debt_cost_monthly",
          "transportation_cost_monthly",
          "number_of_children",
          "credit_score",
        ].includes(key)
      ) {
        application[key] = parseInt(value);
      } else {
        application[key] = value;
      }
    }

    // Handle checkbox when unchecked
    if (!application.has_payment_remarks) {
      application.has_payment_remarks = false;
    }

    try {
      const response = await fetch("/decision", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(application),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const decision = await response.json();
      displayResult(decision);
      loadHistory(); // Refresh history after new decision
    } catch (error) {
      resultDiv.innerHTML = `
                <div class="result rejected">
                    <strong>Error:</strong> ${error.message}
                </div>
            `;
    }
  });

  function displayResult(decision) {
    const isApproved = decision.is_approved;
    const statusClass = isApproved ? "approved" : "rejected";
    const statusText = isApproved ? "✅ APPROVED" : "❌ REJECTED";

    let detailsHtml = "";

    if (isApproved) {
      detailsHtml = `
                <div class="result-details">
                    <strong>Maximum Loan Amount:</strong> ${new Intl.NumberFormat().format(
                      decision.max_loan_amount
                    )} <br>
                    <strong>Interest Rate:</strong> ${(
                      decision.interest_rate * 100
                    ).toFixed(2)}% <br>
                    <strong>Maximum Duration:</strong> ${
                      decision.max_duration_years
                    } years <br>
                    <strong>Monthly Disposable Amount:</strong> ${new Intl.NumberFormat().format(
                      decision.monthly_disposable_amount
                    )}
                </div>
            `;
    } else {
      detailsHtml = `
                <div class="result-details">
                    <strong>Rejection Reason:</strong> ${decision.rejection_reason}
                </div>
            `;
    }

    resultDiv.innerHTML = `
            <div class="result ${statusClass}">
                <strong>${statusText}</strong>
                ${detailsHtml}
            </div>
        `;
  }

  async function loadHistory() {
    try {
      const response = await fetch("/history");
      if (!response.ok) return;
      
      const history = await response.json();
      displayHistory(history);
    } catch (error) {
      console.error("Failed to load history:", error);
    }
  }

  function displayHistory(history) {
    if (!history || history.length === 0) {
      historyDiv.innerHTML = '<p style="color: #888;">No recent decisions</p>';
      return;
    }

    const historyHtml = history
      .reverse() // Show newest first
      .map(decision => {
        const statusClass = decision.is_approved ? "approved" : "rejected";
        const statusText = decision.is_approved ? "✅ APPROVED" : "❌ REJECTED";
        const timestamp = new Date(decision.timestamp).toLocaleString();
        
        let details = "";
        if (decision.is_approved) {
          details = `Amount: ${new Intl.NumberFormat().format(decision.max_loan_amount)} | Rate: ${(decision.interest_rate * 100).toFixed(2)}%`;
        } else {
          details = `Reason: ${decision.rejection_reason}`;
        }

        return `
          <div class="history-item ${statusClass}">
            <strong>App ${decision.application_id}: ${statusText}</strong><br>
            ${details}<br>
            <span class="history-timestamp">${timestamp}</span>
          </div>
        `;
      })
      .join("");

    historyDiv.innerHTML = historyHtml;
  }
});
