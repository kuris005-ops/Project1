async function submitForm(){
    const input_info = {age: Number(document.getElementById("age").value),
    DebtRatio: Number(document.getElementById("DebtRatio").value),
    RevolvingUtilizationOfUnsecuredLines: Number(document.getElementById("RevolvingUtilizationOfUnsecuredLines").value),
    MonthlyIncome: null,
    NumberOfTimes90DaysLate: 0,
    NumberRealEstateLoansOrLines: 0,
    NumberOfDependents: null,
    NumberOfOpenCreditLinesAndLoans: 5,
    "NumberOfTime30-59DaysPastDueNotWorse": 0,
    "NumberOfTime60-89DaysPastDueNotWorse": 0};

    const res = await fetch("http://127.0.0.1:8000/result", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input_info)});

    const data = await res.json();
    
    document.getElementById("output").innerText = JSON.stringify(data, null, 2);
    }
