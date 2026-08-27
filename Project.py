
# Data Types and Variables Demonstration
age = 28
salary = 4500.50
name = "Popescu Elena"
is_employed = True

print(f"Name: {name}, Type: {type(name)}")
print(f"Age: {age}, Type: {type(age)}")
print(f"Salary: {salary}, Type: {type(salary)}")
print(f"Employed: {is_employed}, Type: {type(is_employed)}")

# Comprehensive Financial Analysis Program
def calculate_simple_interest(principal, rate, time):
    return (principal * rate * time) / 100

def calculate_compound_interest(principal, rate, time):
    return principal * ((1 + (rate / 100)) ** time) - principal

def calculate_loan_repayment(principal, rate, time):
    monthly_rate = rate / (12 * 100)
    months = time * 12
    if monthly_rate == 0:
        return principal / months  # Simple division if interest rate is 0
    emi = (principal * monthly_rate * (1 + monthly_rate) ** months) / ((1 + monthly_rate) ** months - 1)
    return emi
# Salary and Deduction Calculation
gross_salary = float(input("Enter your gross salary: "))
income_tax_rate = float(input("Enter your income tax rate (%): ")) / 100
health_insurance = float(input("Enter your health insurance rate (%): ")) / 100

income_tax = gross_salary * income_tax_rate
insurance_deduction = gross_salary * health_insurance
net_salary = gross_salary - (income_tax + insurance_deduction)

print(f"Gross Salary: {gross_salary:.2f} lei")
print(f"Income Tax Deduction: {income_tax:.2f} lei")
print(f"Health Insurance Deduction: {insurance_deduction:.2f} lei")
print(f"Net Salary: {net_salary:.2f} lei")

# Financial Calculations with User Input
principal = float(input("Enter loan amount: "))
interest_rate = float(input("Enter annual interest rate (%): "))
years = float(input("Enter loan duration in years: "))

print(f"Simple Interest: {calculate_simple_interest(principal, interest_rate, years):.2f}")
print(f"Compound Interest: {calculate_compound_interest(principal, interest_rate, years):.2f}")
print(f"Monthly Loan Repayment: {calculate_loan_repayment(principal, interest_rate, years):.2f}")
