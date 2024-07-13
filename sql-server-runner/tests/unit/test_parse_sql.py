"""
Unit Tests for ParseSQL Classes

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from src.runner.models.parse_sql import ParseSQL


def test_sql_parser_extracting_table_name():
    """Test the extract_table_name method."""

    p = ParseSQL()

    result = p.extract_tables(
        "SELECT TOP 5 ShipCountry, COUNT(OrderID) as NumberOfOrders FROM Orders GROUP BY ShipCountry ORDER BY NumberOfOrders DESC;"
    )
    assert result == ["Orders"]

    result = p.extract_tables("SELECT * FROM Employees;")
    assert result == ["Employees"]

    result = p.extract_tables("SELECT TOP 5 ProductName FROM Products WHERE Discontinued = 1;")
    assert result == ["Products"]

    result = p.extract_tables(
        "SELECT FirstName, LastName FROM Employees WHERE City = 'London' ORDER BY LastName;"
    )
    assert result == ["Employees"]

    result = p.extract_tables(
        "SELECT TOP 5 Categories.CategoryName, COUNT(Products.ProductID) AS ProductCount FROM Categories INNER JOIN Products ON Categories.CategoryID = Products.CategoryID GROUP BY Categories.CategoryName;"
    )
    assert result == ["Categories"]

    result = p.extract_tables(
        "SELECT TOP 5 ProductName, SUM(Quantity) AS TotalSalesVolume FROM Order_Details JOIN Products ON Order_Details.ProductID = Products.ProductID GROUP BY ProductName;"
    )
    assert result == ["Order_Details"]

    result = p.extract_tables(
        "SELECT TOP 5 Customers.CustomerID, Customers.CompanyName, COUNT(Orders.OrderID) AS NumberOfOrders FROM Customers JOIN Orders ON Customers.CustomerID = Orders.CustomerID GROUP BY Customers.CustomerID, Customers.CompanyName ORDER BY NumberOfOrders DESC;"
    )
    assert result == ["Customers"]

    result = p.extract_tables(
        "SELECT TOP 5 Suppliers.CompanyName, COUNT(Products.ProductID) AS OutOfStockProducts FROM Suppliers INNER JOIN Products ON Suppliers.SupplierID = Products.SupplierID WHERE Products.UnitsInStock = 0 GROUP BY Suppliers.CompanyName ORDER BY OutOfStockProducts DESC;"
    )
    assert result == ["Suppliers"]

    result = p.extract_tables(
        "SELECT TOP 5 Categories.CategoryName, SUM(Order_Details.UnitPrice * Order_Details.Quantity) AS TotalRevenue FROM Categories JOIN Products ON Categories.CategoryID = Products.CategoryID JOIN Order_Details ON Products.ProductID = Order_Details.ProductID GROUP BY Categories.CategoryName ORDER BY TotalRevenue DESC"
    )
    assert result == ["Categories"]

    result = p.extract_tables(
        "SELECT TOP 3 Employees.EmployeeID, Employees.FirstName, Employees.LastName, SUM(Order_Details.UnitPrice * Order_Details.Quantity) AS TotalSales FROM Employees JOIN Orders ON Employees.EmployeeID = Orders.EmployeeID JOIN Order_Details ON Orders.OrderID = Order_Details.OrderID GROUP BY Employees.EmployeeID,Employees.FirstName, Employees.LastName ORDER BY TotalSales DESC"
    )
    assert result == ["Employees"]

    result = p.extract_tables(
        "SELECT TOP 1 DATEPART(MONTH, OrderDate) AS MONTH, SUM(UnitPrice * Quantity) AS TotalSales FROM Orders JOIN Order_Details ON Orders.OrderID = Order_Details.OrderID GROUP BY DATEPART(MONTH, OrderDate) ORDER BY TotalSales DESC"
    )
    assert result == ["Orders"]

    result = p.extract_tables(
        "SELECT TOP 5 Customers.CustomerID, AVG(Order_Details.UnitPrice * Order_Details.Quantity) AS AverageOrderValue FROM Customers JOIN Orders ON Customers.CustomerID = Orders.CustomerID JOIN Order_Details ON Orders.OrderID = Order_Details.OrderID GROUP BY Customers.CustomerID"
    )
    assert result == ["Customers"]
