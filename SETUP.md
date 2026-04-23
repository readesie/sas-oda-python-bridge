# SETUP.md — Connecting saspy to SAS OnDemand for Academics

This guide walks through configuring `saspy` to connect to SAS ODA so you can submit SAS code and retrieve results directly from Python.

---

## Step 1 — Install dependencies

```bash
pip install saspy pandas pyreadstat openpyxl jupyter
```

---

## Step 2 — Locate your saspy config file

After installing saspy, find where it expects its config:

```python
import saspy
print(saspy.__file__)
# e.g. /usr/local/lib/python3.10/site-packages/saspy/__init__.py
# config lives at: /usr/local/lib/python3.10/site-packages/saspy/sascfg.py
```

Copy the template to a personal location so upgrades don't overwrite it:

```bash
cp /path/to/saspy/sascfg.py ~/.sascfg_personal.py
```

Then tell saspy to use your personal config:

```python
import saspy
saspy.SAScfg = '/Users/yourname/.sascfg_personal.py'
```

Or set the environment variable:

```bash
export SASPY_CONFIG=/Users/yourname/.sascfg_personal.py
```

---

## Step 3 — Configure for SAS ODA (IOM connection)

SAS ODA uses an **IOM (Integrated Object Model)** connection over the internet. Add this block to your `sascfg_personal.py`:

```python
SAS_config_names = ['oda']

oda = {
    'iomhost'   : 'odaws01-usw2.oda.sas.com',   # US West; see note below for other regions
    'iomport'   : 8591,
    'authkey'   : 'oda',                          # matches your authinfo entry (see Step 4)
    'encoding'  : 'utf-8',
}
```

**ODA host by region:**

| Region | Host |
|---|---|
| US West (default) | `odaws01-usw2.oda.sas.com` |
| US East | `odaws01-use2.oda.sas.com` |
| EU (Frankfurt) | `odaws01-euc1.oda.sas.com` |
| AP (Tokyo) | `odaws01-apne1.oda.sas.com` |

Check your ODA welcome email or account settings if unsure which region you're on.

---

## Step 4 — Store credentials in .authinfo

Never hardcode your ODA username/password in scripts. Store them in a `.authinfo` file:

```bash
# ~/.authinfo  (or ~/_authinfo on Windows)
# Format: machine <host> login <username> password <password>

machine odaws01-usw2.oda.sas.com login your_oda_email@university.edu password YourODApassword
```

Secure the file:

```bash
chmod 600 ~/.authinfo
```

The `authkey` value in sascfg (`'oda'`) just names the connection — saspy matches credentials by hostname automatically.

---

## Step 5 — Test the connection

```python
import saspy

sas = saspy.SASsession(cfgname='oda')
# You should see: SAS Connection established. Kernel version...

print(sas.sasver())  # prints SAS version info
sas.endsas()
```

If you see a connection error, double-check:
- Your ODA account is active (log in via browser to confirm)
- The hostname matches your region
- `.authinfo` permissions are `600`
- You're not behind a firewall that blocks port `8591`

---

## Step 6 — Running without saspy (offline / no ODA session)

Modules `01_data_exchange` and `04_ods_output_parsing` use `pyreadstat` and standard file I/O — **no live SAS session required**. You can work with `.sas7bdat` files that were exported from ODA and saved locally.

```python
import pyreadstat
df, meta = pyreadstat.read_sas7bdat('data/my_dataset.sas7bdat')
print(df.head())
```

---

## Troubleshooting

| Error | Likely cause | Fix |
|---|---|---|
| `SSPIError` or auth failure | Wrong password in `.authinfo` | Re-enter, check for typos |
| `Connection refused` on port 8591 | Firewall / VPN | Disable VPN or try a different network |
| `No SAS_config_names found` | Config file not loaded | Set `SASPY_CONFIG` env var |
| `UnicodeDecodeError` | Encoding mismatch | Add `'encoding': 'latin1'` to config |

---

## Resources

- [saspy documentation](https://sassoftware.github.io/saspy/)
- [SAS ODA getting started](https://www.sas.com/en_us/software/on-demand-for-academics.html)
- [saspy GitHub](https://github.com/sassoftware/saspy)
