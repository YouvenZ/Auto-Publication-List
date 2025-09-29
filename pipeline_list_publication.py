import requests
import re
import os
from datetime import datetime
import json
import logging
from scholarly import scholarly #pip install scholarly 

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('publication_pipeline.log'),
        logging.StreamHandler()
    ]
)




class PublicationPipeline:
    def __init__(self, config_file='config.json'):
        """Initialize the pipeline with configuration."""
        self.config = self.load_config(config_file)
        self.metrics = {}
        
    def load_config(self, config_file):
        """Load configuration from JSON file."""
        default_config = {
            "scholar_id": "iWgYuY0AAAAJ",
            "citsig": "ACUpqDcAAAAAaNrFMrDIqdJBk4rvb84f0hKEDOg",
            "output_bib": "own-bib.bib",
            "metrics_file": "metrics.tex",
        }
                
        return default_config
    def get_scholar_metrics(self):
        """Fetch metrics from Google Scholar."""
        try:
            logging.info(f"Fetching metrics for scholar ID: {self.config['scholar_id']}")
            author = scholarly.search_author_id(self.config['scholar_id'], filled=True)
            
            self.metrics = {
                'citations': author.get('citedby', 0),
                'hindex': author.get('hindex', 0),
                'i10index': author.get('i10index', 0),
                'publications_count': len(author.get('publications', []))
            }
            
            logging.info(f"Retrieved metrics: {self.metrics}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to fetch Scholar metrics: {e}")
            return False

    def download_bibliography(self):
        """Download bibliography from Google Scholar and save directly."""
        try:
            export_url = f"https://scholar.googleusercontent.com/citations?view_op=export_citations&user={self.config['scholar_id']}&citsig={self.config['citsig']}&hl=en"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            logging.info("Downloading bibliography from Google Scholar...")
            response = requests.get(export_url, headers=headers, timeout=30)
            response.raise_for_status()
            
            content = response.text
            
            # Clean HTML tags if any
            content = re.sub(r'<[^>]+>', '', content)
            
            # Clean up formatting
            content = re.sub(r'\n\s*\n\s*\n', '\n\n', content)
            content = re.sub(r'[ \t]+\n', '\n', content)
            
            # Save bibliography directly (overwrites existing file)
            with open(self.config['output_bib'], 'w', encoding='utf-8') as f:
                f.write(content)
            
            logging.info(f"Bibliography saved to {self.config['output_bib']}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to download bibliography: {e}")
            return False

    def update_metrics_file(self):
        """Update the metrics.tex file with new data."""
        try:
            metrics_content = f"""% This file contains the metrics section that can be automatically updated
% Last updated: {datetime.now().strftime("%B %d, %Y at %H:%M")}

\\makerubrichead{{Metrics}}
\\vspace{{0.5em}}

\\begin{{center}}
\\begin{{tabularx}}{{\\textwidth}}{{@{{}} c @{{\\extracolsep{{\\fill}}}} c @{{\\extracolsep{{\\fill}}}} c @{{\\extracolsep{{\\fill}}}} c @{{}}}}
% Row 1: Google Scholar metrics (automatically updated)
\\metric{{{self.metrics.get('citations', 0)}}}{{Citations}} &
\\metric{{{self.metrics.get('hindex', 0)}}}{{h-index}} &
\\metric{{{self.metrics.get('i10index', 0)}}}{{i10-index}} &
\\metric{{\\total{{books}}}}{{Books}} \\\\[1.5em]

% Row 2: Publication counts from bibliography
\\metric{{\\total{{journalarticles}}}}{{Journals}} &
\\metric{{\\total{{conferences}}}}{{Conferences}} &
\\metric{{\\total{{preprints}}}}{{Preprints}} &
\\metric{{\\total{{patents}}}}{{Patents}}
\\end{{tabularx}}
\\end{{center}}

\\vspace{{0.3em}}
\\begin{{center}}
\\textit{{\\footnotesize *Metrics automatically updated on \\today\\ from Google Scholar.}}
\\end{{center}}
\\vspace{{1em}}
"""
            
            with open(self.config['metrics_file'], 'w', encoding='utf-8') as f:
                f.write(metrics_content)
            
            logging.info(f"Updated {self.config['metrics_file']}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to update metrics file: {e}")
            return False

    def run_pipeline(self):
        """Run the simplified pipeline with metrics."""
        logging.info("=" * 50)
        logging.info("Starting Publication Pipeline")
        logging.info("=" * 50)
        
        
        # Fetch metrics
        if not self.get_scholar_metrics():
            logging.error("Failed to fetch metrics")
            return False
        
        # Download bibliography directly
        if not self.download_bibliography():
            logging.error("Failed to download bibliography")
            return False
        
        # Update metrics file
        if not self.update_metrics_file():
            logging.error("Failed to update metrics file")
            return False
        
        logging.info("Pipeline completed successfully!")
        return True


if __name__ == "__main__":
    pipeline = PublicationPipeline()
    success = pipeline.run_pipeline()
    
    if success:
        print("Pipeline completed successfully!")
        print(f"Metrics: {pipeline.metrics}")
        print(f"Files updated: {pipeline.config['output_bib']}, {pipeline.config['metrics_file']}")
    else:
        print("Pipeline failed. Check the log for details.")