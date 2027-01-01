# React Hooks Guide

## useState Hook
useState is used to manage state in functional components.

Example:
```javascript
const [count, setCount] = useState(0);
```

Common mistakes:
- Directly mutating state
- Not using functional updates

## useEffect Hook
useEffect handles side effects in components.

Syntax:
```javascript
useEffect(() => {
  // effect
  return () => {
    // cleanup
  };
}, [dependencies]);
```

## Performance Optimization
Use React.memo for expensive components.
Use useMemo for expensive calculations.
