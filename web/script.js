async function submitForm(){
    const input_info = {age: Number(document.getElementById("age").value),
  DebtRatio: Number(document.getElementById("DebtRatio").value),
  RevolvingUtilizationOfUnsecuredLines: Number(document.getElementById("RevolvingUtilizationOfUnsecuredLines").value),
  MonthlyIncome: Number(document.getElementById("MonthlyIncome").value),
  NumberOfTimes90DaysLate: Number(document.getElementById("NumberOfTimes90DaysLate").value),
  NumberRealEstateLoansOrLines: Number(document.getElementById("NumberRealEstateLoansOrLines").value),
  NumberOfDependents: Number(document.getElementById("NumberOfDependents").value),
  NumberOfOpenCreditLinesAndLoans: Number(document.getElementById("NumberOfOpenCreditLinesAndLoans").value),
  "NumberOfTime30-59DaysPastDueNotWorse": Number(document.getElementById("NumberOfTime30-59DaysPastDueNotWorse").value),
  "NumberOfTime60-89DaysPastDueNotWorse": Number(document.getElementById("NumberOfTime60-89DaysPastDueNotWorse").value)};

    const res = await fetch("http://127.0.0.1:8000/result", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input_info)});

    const data = await res.json();
    
    document.getElementById("output").innerText = JSON.stringify(data, null, 2);
    
}

async function loadStats() {
  const res = await fetch("http://127.0.0.1:8000/statistics");
  const data = await res.json();
  document.getElementById("statsOutput").innerText = JSON.stringify(data, null, 2);
}

