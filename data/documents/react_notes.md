# React Migration Notes

## Vue to React Migration
Key challenges:
- State management: Vuex → Redux
- Component lifecycle differences
- Event handling syntax changes

Performance tips I learned:
- Use React DevTools Profiler
- Lazy load heavy components
- Memoize expensive renders

## Common Bugs I Fixed
1. Infinite useEffect loops - forgot dependencies
2. Memory leaks - didn't cleanup subscriptions
3. Stale closures in event handlers
