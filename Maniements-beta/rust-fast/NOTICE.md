Experimental local benchmark integration, not the live Maniements service.
Upstream: https://github.com/jdh8/suit-combination
Commit: ed338dd7d3fc913bcd8dbdb1bcf00748aa89c78e
Author: Chen-Pang He. Apache-2.0 (LICENSE).
Built locally with Rust 1.93.0, Cargo.lock, wasm-bindgen 0.2.126, target wasm32-unknown-unknown; no vendor web UI reused. The JS bindings and WASM are generated artifacts. contract-bridge 0.1.4 also declares Apache-2.0. Third-party notices and dependency licenses require a final distribution check before publishing.

Build command: `cargo build --locked --release --target wasm32-unknown-unknown` in upstream web/ at pinned revision, then `wasm-bindgen --target web --out-dir rust-fast web/target/wasm32-unknown-unknown/release/suit_combination_web.wasm`. The prototype ships dynamically no external requests. See THIRD_PARTY_LICENSES.txt and RUST_STD_COPYRIGHT.html for dependency notices.
