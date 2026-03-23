```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source $HOME/.cargo/env
```

```bash
python3.9 -m venv .venv 
source .venv/bin/activate 
pip3 install -r requirements.txt
```


```bash
 maturin develop --release -m pyDF/Cargo.toml
 ```

