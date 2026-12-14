
`default_nettype none

module tt_um_example (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);

    reg [7:0] count;

    // ui_in[0] controls counting.
    // rst_n is the active-low synchronous reset.
    always @(posedge clk) begin
        if (!rst_n)
            count <= 8'd0;
        else if (ena && ui_in[0])
            count <= count + 8'd1;
    end

    // Display counter value on the 8 output pins.
    assign uo_out = count;

    // Bidirectional pins are unused.
    assign uio_out = 8'b0;
    assign uio_oe  = 8'b0;

    // Avoid unused-input warnings.
    wire _unused = &{uio_in, ui_in[7:1], 1'b0};

endmodule

`default_nettype wire
