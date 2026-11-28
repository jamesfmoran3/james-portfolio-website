# Assignment 2: Loops
# GIS 6103 9/3/26

def stringCheck(s):
    """Check whether the user's input is an integer from 1 through 20."""
    if s.isdigit():
        n = int(s)
        if 1 <= n <= 20:
            return n
        else:
            print("Invalid input. Please enter a number between 1 and 20.")
    else:
        print("Invalid input. Please enter a valid integer.")

    return -1


def whileLoop(n):
    """Calculate n! using a while loop."""
    fact = 1
    i = n

    while i > 1:
        fact = fact * i
        i = i - 1

    return fact


def forLoop(n):
    """Calculate n! using a for loop."""
    fact = 1

    for i in range(1, n + 1):
        fact = fact * i

    return fact


# main code
n = -1

while n == -1:
    userInput = input("Please enter a number between 1 and 20: ")
    n = stringCheck(userInput)

whileResult = whileLoop(n)
forResult = forLoop(n)

print("Factorial of", n, "calculated using while loop:", whileResult)
print("Factorial of", n, "calculated using for loop:", forResult)
