// broken fixture: IO_IN_USED with io[0] set although pads.yaml reads no io[0]
module x; localparam logic [37:0] IO_IN_USED = 38'h3F_FFE1_9201; endmodule
