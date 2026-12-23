partdown 2
assembly "Tank level monitor case" {

  use slab_tray = part("slab_tray.part")
  use slab_cap = part("slab_cap.part")
  use slab_board = part("board.part")
  use slab_saddle = part("saddle.part")
  // why: stands upright as it is used, front toward -Y, bottom at z = 0
  frame slab_spot = place(origin: [0, 26, 26], z: [0, -1, 0], x: [1, 0, 0])
  joint slab_on_wall = fixed(slab_spot, slab_tray.back, same_way: true)
  joint slab_cap_on = fixed(slab_tray.back, slab_cap.datum, same_way: true)
  joint slab_board_in = fixed(slab_tray.board_seat, slab_board.seat, same_way: true)
  joint slab_saddle_on = fixed(slab_tray.back, slab_saddle.datum, same_way: true)
  use slab_board_screws = part("screw_pan.part", length: 6, copies: 2)
  joint slab_board_screwed = fixed(slab_board.screw_seats, slab_board_screws.under_head)
  use slab_saddle_screws = part("screw_pan.part", length: 10, copies: 2)
  joint slab_saddle_screwed = fixed(slab_saddle.screw_seats, slab_saddle_screws.under_head)
  // why: the screws cut their own threads in the printed pilot holes
  fit slab_board_threads = threaded(slab_board_screws, slab_tray)
  fit slab_saddle_threads = threaded(slab_saddle_screws, slab_tray)
}
