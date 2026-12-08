#!/bin/bash

if ! ./dokuwiki_to_astro.py; then
  echo -e "\nSummary: dokuwiki_to_astro.py failed."
  echo -e "Status: FAILED\n"

elif ! npm run build; then
  echo -e "\nSummary: npm run build failed."
  echo -e "Status: FAILED\n"

else
  echo -e "\nSummary: Website build works fine."
  echo -e "Status: OK\n"
fi

# EOF