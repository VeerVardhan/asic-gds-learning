import cocotb
from cocotb.triggers import Timer


@cocotb.test()
async def test_project(dut):

    # Initialize all inputs
    dut.clk.value = 0
    dut.rst_n.value = 0
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0

    # Conservative clock for functional verification
    async def tick():
        dut.clk.value = 0
        await Timer(500, unit="ns")

        dut.clk.value = 1
        await Timer(500, unit="ns")

        dut.clk.value = 0
        await Timer(10, unit="ns")

    def check_count(expected):
        value = dut.uo_out.value

        assert value.is_resolvable, (
            f"Unknown output: {value}"
        )

        assert int(value) == expected, (
            f"Expected {expected}, got {value}"
        )

    # Allow initial signals to settle
    await Timer(1000, unit="ns")

    # Hold reset for 10 complete clock cycles
    for _ in range(10):
        await tick()

    dut._log.info(
        f"Output after reset: {dut.uo_out.value}"
    )

    check_count(0)
    dut._log.info("PASS: Reset")

    # Enable counting
    dut.rst_n.value = 1
    dut.ui_in.value = 1

    for expected in range(1, 11):
        await tick()
        check_count(expected)

    dut._log.info("PASS: Counting")

    # Disable counting
    dut.ui_in.value = 0

    for _ in range(5):
        await tick()
        check_count(10)

    dut._log.info("PASS: Enable control")

    # Resume counting and verify overflow
    dut.ui_in.value = 1

    for i in range(246):
        await tick()
        check_count((11 + i) % 256)

    dut._log.info("PASS: Overflow")

    # Verify unused bidirectional pins
    assert int(dut.uio_out.value) == 0
    assert int(dut.uio_oe.value) == 0

    dut._log.info("ALL COUNTER TESTS PASSED")