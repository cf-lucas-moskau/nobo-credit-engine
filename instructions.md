# Interview case / Software Developer / Bank Norwegian

Welcome to the interview case! First of all, thank you for taking the time to apply for this position with us.

We believe that the best way to assess someone’s coding skills and style is to let them work on a small take-home assignment. We have prepared a case that lets you display your unique skills and style on a problem that might represent the work we do on a daily basis (although, due to time and scope constraints, much simplified).

## Task

Your task is to build a simple credit engine.



The credit engine can be a simple script, CLI app or a web app. Anything goes, as long as you provide clear instructions on how to run it. This includes specifying the environment.

The credit engine should have the following features:

- Can ingest data as per the defined interface
- Evaluates pre-screening rules
- Calculates the monthly disposable amount for an applicant
- Calculates the maximum loan amount we can offer based on the calculated monthly disposable amount and loan parameters
- Outputs the decision as per the defined interface

## Input

The input data for the engine has the following format:

```json
  {
    "application_id": int,
    "product_type": str,
    "age": int,
    "gross_income_annual": int,
    "total_sum_debt": int,
    "housing_cost_monthly": int,
    "debt_cost_monthly": int,
    "transportation_cost_monthly": int,
    "number_of_children": int,
    "credit_score": int,
    "has_payment_remarks": bool
  }
```
The input can be one dictionary or a list of dictionaries. Sample data can be found in `/data` directory.
You can assume that the interface is stable, but you should not assume that all the values are always valid or make sense.

## Pre-screening rules

These rules will lead to a rejection of the application. There is no need to consider an application further if one of these is hit. Each product type has a different set of rules and parameters.

**Car loan**
- Age < 25
- Annual gross income < 200k
- Debt to income ratio > 1.5
- Has payment remarks
- Credit score < 100

**Consumer loan**
- Age < 20
- Debt to income ratio > 1.7
- Has payment remarks
- Credit score < 150


**Definitions**

Debt to income ratio = total sum debt / gross income annual


## Cost calculation

Assume flat tax rate per income bracket. Example: Gross income 450k -> Tax rate 20%.

| Gross income | Tax rate       |
|:-------------|:-------------- |
| <350k        | 0.10           |
| [350-400k)   | 0.15           |
| [400-600k)   | 0.20           |
| [600-750k)   | 0.25           |
| >=750k       | 0.30           |


**Definitions**

Monthly disposable amount = monthly gross income - monthly tax - transportation cost - housing costs - debt costs.


## Loan parameters

### Interest rate

| Credit score | Interest rate  |
|:-------------|:-------------- |
| <150         | 0.1599         |
| [150-300)    | 0.1499         |
| [300-450)    | 0.1399         |
| [450-600)    | 0.1299         |
| >=600        | 0.1199         |


### Maximum loan duration

| Loan amount  | Max duration   |
|:-------------|:-------------- |
| <50k         | 5y             |
| [50-100k)    | 8y             |
| >=100k       | 10y            |


## Loan amount calculation

The maximum loan amount is calculated with the basic annuity formula:

$P = PMT \times \frac{1 - (1 + r)^{-n}}{r}$

Where:
- P = loan amount
- PMT = monthly disposable amount
- r = monthly interest rate (annual rate / 12)
- n = number of payment months

Note: Maximum duration depends on the loan amount. You should take this into account in your solution. Consider this part of the challenge. We optimise to grant the largest loan amount possible.

## Output
Your solution should output a dictionary (or a list of dictionaries) with the following format:

```json
// Approved applications
{
    "application_id": 12345,
    "is_approved": true,
    "max_loan_amount": 150000.0,
    "rejection_reason": null,
    "monthly_disposable_amount": null,
    "interest_rate": 0.1399,
    "max_duration_years": 8
}
// Rejected applications
{
    "application_id": 12345,
    "is_approved": false,
    "max_loan_amount": 0.0,
    "rejection_reason": "Age below minimum requirement",  // simple description is fine here
    "monthly_disposable_amount": null,
    "interest_rate": null,
    "max_duration_years": null
}

```

## Guidelines

- You should not use more than 3h on the case. It's fine to leave some corners unpolished if you feel like you are running out of time.
- Use Git for version control. The `.git` folder is included.
- Use whatever tooling you feel is suitable for the project. However, there should not be a need for many dependencies to solve the case.

We have purposely left the specification somewhat flexible. This reflects the real-world challenges of a software developer - sometimes you need to use your judgement and intuition to arrive at the best solution.

### Evaluation
When evaluating a solution, we value

- Correctness
- Good design choices
- Communication
- Pythonic code
- Adherence to PEP8
- Good Git practices

You should also be able to reason about your design choices to a technical audience.

If you have extra time, you can consider the following questions:

- How would you extend your solution to accommodate for more products or expanding to new countries?
- Could we put some of the parameters in configuration files? How would you do it?s
- How would you make sure there is a clear audit trail for each credit decision?


### Delivery

Deliver the solution in a zipped folder by email to `lle@banknorwegian.no`. The folder  should contain

- your solution
- any documentation or other supporting files
- a specification of a reproducible environment and an instruction how to run it
- the `.git` folder

## Contact
If you have any questions about the case, please contact Lassi Lehtonen by mail at `lle@banknorwegian.no`.

Happy coding!
