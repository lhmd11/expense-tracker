import unittest
from unittest.mock import patch
from io import StringIO
from contextlib import redirect_stdout

from expense_tracker.expenses import (
    calculate_tax,
    calculate_total,
    calculate_total_with_tax,
    record_expense,
)

class TestTaxCalculations(unittest.TestCase):
    def test_calculate_tax(self):
        result = calculate_tax(100)
        self.assertEqual(result, 10.0)
        

    def test_calculate_total_with_tax(self):
        result = calculate_total_with_tax(100)
        self.assertEqual(result, 110.0)

    def test_calculate_tax_with_zero(self):
        result = calculate_tax(0)
        self.assertEqual(result, 0)   

    def test_calculate_tax_with_negative_amount(self):
        with self.assertRaises(ValueError) as error:
            calculate_tax(-100)

        self.assertEqual(
            str(error.exception),
            "Amount cannot be negative"
        )



class TestExpenseCalculations(unittest.TestCase):

    def test_decimal_calculation(self):
        result = 0.1 + 0.2
        self.assertAlmostEqual(result, 0.3)

    def test_calculate_total(self):
        expenses = [
            {"description": "Lunch", "amount": 25.50, "category": "Food"},
            {"description": "Bus", "amount": 5.00, "category": "Transport"},
        ]

        result = calculate_total(expenses)
        self.assertEqual(result, 30.50)
    
    def test_calculate_total_with_empty_list(self):
        result = calculate_total([])
        self.assertEqual(result, 0)


    def test_calculate_total_with_multiple_expenses(self):
        expenses = [
            {"description": "Lunch", "amount": 25.50, "category": "Food"},
            {"description": "Bus", "amount": 5.00, "category": "Transport"},
            {"description": "Coffee", "amount": 12.00, "category": "Food"},
            {"description": "Books", "amount": 80.00, "category": "Education"},
        ]

        result = calculate_total(expenses)
        self.assertEqual(result, 122.50)
    
class TestRecordExpense(unittest.TestCase):

    def setUp(self):
        self.expected_description = "Lunch"
        self.expected_category = "Food"
        self.expected_amount = 100.0

    @patch("builtins.input", side_effect=["Lunch", "Food", "100"])
    def test_record_expense(self, mock_input):
        result = record_expense(1)

        self.assertEqual(result["description"], self.expected_description)
        self.assertEqual(result["category"], self.expected_category)
        self.assertEqual(result["amount"], self.expected_amount)
        self.assertEqual(result["id"], 1)

    @patch("builtins.input", side_effect=["", "Lunch", "Food", "100"])
    def test_record_expense_with_empty_description(self, mock_input):
       
        result = record_expense(1)
        self.assertEqual(mock_input.call_count, 4)
        self.assertEqual(result["description"], self.expected_description)
        self.assertEqual(result["category"], self.expected_category)
        self.assertEqual(result["amount"], self.expected_amount)

    @patch(
        "builtins.input",
        side_effect=["Lunch", "Food", "abc", "0", "100"]
    )
    def test_record_expense_with_invalid_amount(self, mock_input):
        result = record_expense(1)
        
        self.assertEqual(result["amount"], self.expected_amount)
        self.assertEqual(mock_input.call_count, 5)
        
    @patch(
        "builtins.input",
        side_effect=["Lunch", "Food", "-50", "100"]
    )
    def test_record_expense_with_negative_amount(self, mock_input):
        result = record_expense(1)
        self.assertEqual(result["amount"], self.expected_amount)  
        self.assertEqual(mock_input.call_count, 4)  
    #Arrange
    @patch(
        "builtins.input",
        side_effect=["Lunch", "", "Food", "100"]
    )
    def test_record_expense_with_empty_category(self, mock_input):
        #Act
        result = record_expense(1)
        #Assert
        self.assertEqual(result["description"], self.expected_description)
        self.assertEqual(result["category"], self.expected_category)
        self.assertEqual(result["amount"], self.expected_amount)
        self.assertEqual(mock_input.call_count, 4)  

if __name__ == "__main__":
    unittest.main()