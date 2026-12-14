
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import Timer


@cocotb.test()
async def test_project(dut):
    # Initialize inputs before starting the clock
    dut.clk.value = 0
    dut.rst_n.value = 0
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0

    clock = Clock(dut.clk, 20, unit="ns")
    cocotb.start_soon(clock.start())

    # Sample well after the rising edge to avoid a race
    async def tick():
        await Timer(20, unit="ns")

    # Apply synchronous reset
    await tick()
    assert int(dut.uo_out.value) == 0, "Reset failed"

    # Release reset and enable counting
    dut.rst_n.value = 1
    dut.ui_in.value = 1

    for expected in range(1, 11):
        await tick()
        actual = int(dut.uo_out.value)
        assert actual == expected, (
            f"Expected {expected}, got {actual}"
        )

    dut._log.info("PASS: Counting")

    # Disable counting
    dut.ui_in.value = 0

    for _ in range(5):
        await tick()
        assert int(dut.uo_out.value) == 10

    dut._log.info("PASS: Enable control")

    # Resume and verify wraparound
    dut.ui_in.value = 1

    for i in range(246):
        await tick()

    assert int(dut.uo_out.value) == 0, "Overflow failed"

    # Check unused bidirectional outputs
    assert int(dut.uio_out.value) == 0
    assert int(dut.uio_oe.value) == 0

    dut._log.info("ALL COUNTER TESTS PASSED")
