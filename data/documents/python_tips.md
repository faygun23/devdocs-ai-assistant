# Python Best Practices

## List Comprehensions
Faster than loops for creating lists.

Good:
result = [x * 2 for x in range(10)]

Bad:
result = []
for x in range(10):
    result.append(x * 2)

## Dictionary Usage
Use get() with default values:
value = my_dict.get('key', 'default')

## Error Handling
Always use specific exceptions:
try:
    risky_operation()
except ValueError as e:
    handle_error(e)
