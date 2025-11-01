# Standard test utilities for hardware testing
# All hardware tests follow this pattern:
# - test(duration_s=10) - runs test for specified duration
# - Provides periodic progress output
# - Graceful handling of tests

import utime


def run_test(test_name, duration_s=10, test_func=None, interval_ms=100):
    """
    Standard test runner for hardware components.

    Args:
        test_name: Name of component being tested
        duration_s: How long to run the test (seconds)
        test_func: Callable that performs one test iteration
        interval_ms: Milliseconds between test iterations

    Example:
        def test(duration_s=10):
            def _test():
                sensor_value = read_sensor()
                print('Value: %d' % sensor_value)

            run_test('MySensor', duration_s, _test)
    """
    print("--- %s test (duration: %ds) ---" % (test_name, duration_s))
    start_time = utime.time()

    if test_func is None:
        return

    iteration = 0
    try:
        while utime.time() - start_time < duration_s:
            test_func()
            iteration += 1
            utime.sleep_ms(interval_ms)
    except KeyboardInterrupt:
        print("\n%s test interrupted" % test_name)
    except Exception as e:
        print("%s test error: %s" % (test_name, str(e)))

    print("%s test complete (%d iterations)" % (test_name, iteration))
