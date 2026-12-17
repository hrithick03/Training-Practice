from mcp.server.fastmcp import FastMCP

# Create MCP server
mcp = FastMCP("Simple_Calculator")

# Tool 1
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b

# Tool 2
@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers"""
    return a * b

# Tool 3
@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Subtract two numbers"""
    return a - b
@mcp.tool()
def divide(a: int, b: int) -> float:
    """Divide two numbers"""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
@mcp.tool()
def average(numbers: list) -> float:
    """Calculate the average of a list of numbers"""
    if not numbers:
        raise ValueError("List is empty")
    return sum(numbers) / len(numbers)
# Start MCP server
if __name__ == "__main__":
    mcp.run()