#!/usr/bin/env python3
"""
Mt5-Lab Professional ChatGPT Web Integration
Web-based AI-powered MQL5 development with GitHub feedback loops
"""

import os
import sys
import json
import time
import subprocess
from datetime import datetime
from typing import Dict, List, Optional

class Mt5LabChatGPTIntegration:
    def __init__(self):
        self.github_repo = "Mt5-Lab"
        self.github_owner = self.get_git_username()
        self.working_dir = os.getcwd()
        print("🌐 ChatGPT Web Interface Mode - Use ChatGPT directly with enhanced prompts")
    
    def get_git_username(self) -> str:
        """Get GitHub username from git config"""
        try:
            result = subprocess.run(['git', 'config', 'user.name'], 
                                  capture_output=True, text=True)
            return result.stdout.strip() if result.returncode == 0 else "user"
        except:
            return "user"
    
    def get_github_status(self) -> Dict:
        """Get latest GitHub Actions status"""
        try:
            result = subprocess.run(['gh', 'run', 'list', '--limit', '1', '--json', 
                                   'status,conclusion,workflowName,createdAt'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                runs = json.loads(result.stdout)
                return runs[0] if runs else {}
        except:
            pass
        return {}
    
    def analyze_validation_results(self) -> Dict:
        """Analyze latest validation results from GitHub Actions"""
        validation_file = "mql5_validation_results.json"
        if os.path.exists(validation_file):
            try:
                with open(validation_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {}
    
    def generate_enhanced_prompt(self, user_request: str, context: Dict = None) -> str:
        """Generate enhanced prompt for ChatGPT with GitHub feedback integration"""
        
        github_status = self.get_github_status()
        validation_results = self.analyze_validation_results()
        
        base_prompt = f"""
# ChatGPT: Mt5-Lab Professional Trading Suite Generator

## Repository Context & Integration
- **Repository:** {self.github_owner}/{self.github_repo}  
- **GitHub Actions Status:** {github_status.get('conclusion', 'Ready')}
- **Last Validation:** {len(validation_results)} files analyzed
- **Working Directory:** {self.working_dir}

## User Request
{user_request}

## GitHub CI/CD Integration Requirements
Your generated code will be automatically tested via GitHub Actions:

### Validation Standards (CRITICAL)
- ✅ Must compile with `#property strict` and zero warnings
- ✅ Include proper OnInit(), OnDeinit() functions  
- ✅ Expert Advisors must have OnTick()
- ✅ Indicators must have OnCalculate()
- ✅ Perfect brace matching {{ and }}
- ✅ Professional error handling and input validation

### Repository Structure
```
Mt5-Lab/
├── Experts/           # Expert Advisors (.mq5)
├── Indicators/        # Custom Indicators (.mq5) 
├── Scripts/           # Utility Scripts (.mq5)
├── Python/            # Analysis Scripts (.py)
├── Tests/             # Unit Tests
└── .github/workflows/ # CI/CD Pipeline
```

### ChatGPT-GitHub Workflow
1. **You generate** professional MQL5 code
2. **User saves** to appropriate repository folders
3. **GitHub Actions** automatically validates and tests
4. **Results feed back** into next development cycle
5. **Continuous improvement** through validation feedback

## Professional MQL5 Standards (NON-NEGOTIABLE)
- Complete header documentation with strategy description
- Grouped input parameters with tooltips and validation  
- Professional UI/dashboard elements where applicable
- Non-repaint signal generation (closed bars only, shift>=1)
- Comprehensive risk management and error handling
- Optimization-ready parameter structure
- CSV logging for professional trade analysis

## Expected File Output Format
Generate complete, production-ready files using this structure:

```
// File: Indicators/YourIndicator.mq5
[Complete MQL5 indicator code here]

// File: Experts/YourEA.mq5  
[Complete MQL5 EA code here]
```

## Previous GitHub Validation Feedback
"""

        if validation_results:
            failed_files = [r for r in validation_results if not r.get('Valid', True)]
            if failed_files:
                base_prompt += f"\n### Issues to Address from Last Run:\n"
                for failure in failed_files[:3]:
                    base_prompt += f"- **{failure.get('File', 'Unknown')}**: {', '.join(failure.get('Issues', []))}\n"
            else:
                base_prompt += "\n### Last Validation: ✅ All files passed validation\n"
        
        base_prompt += """
## Deployment Instructions
After generation:
1. Save Indicator to `Mt5-Lab/Indicators/[filename].mq5`
2. Save EA to `Mt5-Lab/Experts/[filename].mq5` 
3. Commit files to trigger GitHub Actions
4. Monitor results at: `https://github.com/""" + f"{self.github_owner}/{self.github_repo}" + """/actions`
5. Download compiled .ex5 files from GitHub Artifacts

**Generate professional, GitHub Actions-compatible MQL5 code now.**
"""
        
        return base_prompt
    
    def save_generated_files(self, content: str, file_type: str = "trading_suite"):
        """Save generated content to appropriate files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Try to parse multiple files from content
        if "// File: Indicators/" in content and "// File: Experts/" in content:
            # Multiple files detected
            parts = content.split("// File: ")
            for part in parts[1:]:  # Skip empty first part
                lines = part.strip().split('\n')
                if lines:
                    file_path = lines[0].strip()
                    file_content = '\n'.join(lines[1:])
                    
                    # Ensure directory exists
                    dir_name = os.path.dirname(file_path)
                    if dir_name:
                        os.makedirs(dir_name, exist_ok=True)
                    
                    # Save file
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(file_content)
                    print(f"✅ Saved: {file_path}")
        
        else:
            # Single file or manual save needed
            print("📁 Save the generated code to these locations:")
            print(f"   Indicator: Indicators/Generated_{timestamp}.mq5")
            print(f"   EA: Experts/Generated_{timestamp}.mq5")
    
    def commit_and_trigger_pipeline(self, message: str):
        """Commit changes and trigger GitHub Actions pipeline"""
        try:
            subprocess.run(['git', 'add', '.'], check=True)
            subprocess.run(['git', 'commit', '-m', message], check=True)
            subprocess.run(['git', 'push', 'origin', 'main'], check=True)
            
            print("✅ Changes committed and pushed to GitHub")
            print("🔄 GitHub Actions CI/CD pipeline triggered")
            print(f"📊 Monitor at: https://github.com/{self.github_owner}/{self.github_repo}/actions")
            
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Git operation failed: {e}")
            return False
    
    def wait_for_pipeline_results(self, timeout_minutes: int = 10):
        """Wait for and analyze pipeline results"""
        print(f"⏳ Monitoring CI/CD results (timeout: {timeout_minutes} minutes)...")
        
        start_time = time.time()
        while time.time() - start_time < timeout_minutes * 60:
            status = self.get_github_status()
            
            if status.get('status') == 'completed':
                conclusion = status.get('conclusion', 'unknown')
                print(f"\n🏁 Pipeline completed with status: {conclusion}")
                
                if conclusion == 'success':
                    print("✅ All validations passed!")
                    print("📦 Compiled .ex5 files available for download")
                elif conclusion == 'failure':
                    print("❌ Validation failed - check GitHub Actions for details")
                    print("🔄 Use results to improve next generation")
                else:
                    print(f"⚠️ Pipeline completed with status: {conclusion}")
                
                return conclusion
            
            print(".", end="", flush=True)
            time.sleep(10)
        
        print(f"\n⏰ Timeout reached ({timeout_minutes} minutes)")
        return "timeout"
    
    def interactive_mode(self):
        """Interactive ChatGPT development mode"""
        print("\n🚀 Mt5-Lab Professional ChatGPT Integration")
        print("=" * 60)
        print("Features:")
        print("- 🌐 ChatGPT web interface integration") 
        print("- 🔄 GitHub Actions CI/CD automation")
        print("- 📊 Automated validation and testing")
        print("- 📈 Professional trading system templates")
        print("- 🎯 Feedback loops for continuous improvement")
        print("\nWorkflow:")
        print("1. Generate enhanced prompts here")
        print("2. Copy prompts to ChatGPT (with repository context)")  
        print("3. Save generated code to repository")
        print("4. GitHub Actions tests automatically")
        print("5. Use results to improve next iteration")
        
        while True:
            print("\n" + "="*60)
            print("OPTIONS:")
            print("1. 📊 Generate Indicator Prompt")
            print("2. 🤖 Generate Expert Advisor Prompt") 
            print("3. 🎯 Generate Complete Trading Suite Prompt")
            print("4. 📈 Generate Custom System Prompt")
            print("5. 🔍 Check GitHub Actions Status")
            print("6. 📋 View Latest Validation Results")
            print("7. 🔄 Commit & Trigger Pipeline")
            print("8. 📦 Quick File Save Helper")
            print("9. 🚪 Exit")
            
            choice = input("\nSelect option (1-9): ").strip()
            
            if choice == '9':
                break
            elif choice == '1':
                self.generate_indicator_prompt()
            elif choice == '2':
                self.generate_ea_prompt()
            elif choice == '3':
                self.generate_suite_prompt()
            elif choice == '4':
                self.generate_custom_prompt()
            elif choice == '5':
                self.show_github_status()
            elif choice == '6':
                self.show_validation_results()
            elif choice == '7':
                self.commit_current_files()
            elif choice == '8':
                self.file_save_helper()
            else:
                print("❌ Invalid option")
    
    def generate_indicator_prompt(self):
        """Generate professional indicator prompt"""
        description = input("\n📊 Describe your indicator (e.g., 'RSI with EMA filter and alerts'): ").strip()
        if not description:
            return
        
        prompt = self.generate_enhanced_prompt(f"""
Create a professional MQL5 indicator with the following specifications:
{description}

Requirements:
- Complete indicator with professional dashboard
- Non-repaint signal generation (use closed bars only)
- Alert system (popup, email, push notifications)
- Customizable visual elements and colors
- Professional input parameter grouping with tooltips
- Comprehensive header documentation
- Optimization-ready design

File Output: Indicators/Professional_Indicator.mq5
""")
        
        self.display_prompt_for_chatgpt(prompt, "Professional Indicator")
    
    def generate_ea_prompt(self):
        """Generate professional Expert Advisor prompt"""
        description = input("\n🤖 Describe your EA (e.g., 'Grid trading with risk management'): ").strip()
        if not description:
            return
        
        prompt = self.generate_enhanced_prompt(f"""
Create a professional MQL5 Expert Advisor with the following specifications:
{description}

Requirements:
- Advanced risk management system with position sizing
- Multiple entry/exit strategies and filters
- Comprehensive trade management (SL, TP, trailing)
- Professional trade logging to CSV files
- Input parameter structure optimized for testing
- Robust error handling and validation
- OnTester() function for optimization

File Output: Experts/Professional_EA.mq5
""")
        
        self.display_prompt_for_chatgpt(prompt, "Professional Expert Advisor")
    
    def generate_suite_prompt(self):
        """Generate complete trading suite prompt"""
        print("\n🎯 Professional Trading Suite Generator")
        system_type = input("System type (scalp/swing/trend/custom): ").strip().lower()
        strategy = input("Brief strategy description: ").strip()
        
        prompt = self.generate_enhanced_prompt(f"""
Create a complete professional MQL5 trading suite consisting of:

1. **Professional Indicator** with dashboard and signal arrows
2. **Expert Advisor** that reads indicator signals via iCustom
3. **Advanced risk management** and position sizing algorithms
4. **Multi-timeframe** analysis and confirmation
5. **Professional UI** elements and comprehensive alerting

Trading Style: {system_type}
Strategy: {strategy}

Requirements:
- Perfect integration between indicator and EA
- Non-repaint signal generation guaranteed
- Advanced risk management with drawdown protection  
- Professional documentation and error handling
- GitHub CI/CD pipeline compatibility
- Optimization-ready parameter structure

File Outputs:
- File: Indicators/TradingSuite_Indicator.mq5
- File: Experts/TradingSuite_EA.mq5
""")
        
        self.display_prompt_for_chatgpt(prompt, "Complete Trading Suite")
    
    def generate_custom_prompt(self):
        """Generate custom trading system prompt"""
        description = input("\n📈 Describe your custom trading system: ").strip()
        if not description:
            return
        
        prompt = self.generate_enhanced_prompt(description)
        self.display_prompt_for_chatgpt(prompt, "Custom Trading System")
    
    def display_prompt_for_chatgpt(self, prompt: str, system_type: str):
        """Display formatted prompt for ChatGPT"""
        print("\n" + "="*80)
        print(f"📋 ENHANCED PROMPT FOR CHATGPT - {system_type.upper()}")
        print("="*80)
        print("INSTRUCTIONS:")
        print("1. Copy the prompt below")
        print("2. Go to ChatGPT with your Mt5-Lab repository context")
        print("3. Paste the prompt")
        print("4. Review and save the generated code")
        print("5. Return here to commit and test")
        print("="*80)
        print("\nPROMPT TO COPY:")
        print("-"*80)
        print(prompt)
        print("-"*80)
        
        input("\nPress Enter after you've copied the prompt to ChatGPT...")
        
        proceed = input("Have you generated and saved the code? (y/n): ").strip().lower()
        if proceed == 'y':
            print("\n🎯 Next Steps:")
            print("1. Option 7: Commit & Trigger Pipeline")
            print("2. Option 5: Check GitHub Actions Status")
            print("3. Monitor validation results and iterate")
    
    def show_github_status(self):
        """Show current GitHub Actions status"""
        print("\n📊 GitHub Actions Status:")
        status = self.get_github_status()
        
        if status:
            print(f"Workflow: {status.get('workflowName', 'Unknown')}")
            print(f"Status: {status.get('status', 'Unknown')}")
            print(f"Conclusion: {status.get('conclusion', 'Unknown')}")
            print(f"Created: {status.get('createdAt', 'Unknown')}")
        else:
            print("No recent workflow runs found")
        
        print(f"\n🔗 Full details: https://github.com/{self.github_owner}/{self.github_repo}/actions")
    
    def show_validation_results(self):
        """Show latest validation results"""
        print("\n🔍 Latest Validation Results:")
        results = self.analyze_validation_results()
        
        if results:
            valid_count = sum(1 for r in results if r.get('Valid', False))
            total_count = len(results)
            
            print(f"Total Files: {total_count}")
            print(f"Valid Files: {valid_count}")
            print(f"Invalid Files: {total_count - valid_count}")
            
            print("\nFile Details:")
            for result in results:
                status = "✅" if result.get('Valid', False) else "❌"
                print(f"{status} {result.get('File', 'Unknown')} ({result.get('Type', 'Unknown')})")
                
                if not result.get('Valid', False) and result.get('Issues'):
                    for issue in result.get('Issues', []):
                        print(f"   • {issue}")
        else:
            print("No validation results available")
            print("Run option 7 to commit files and trigger validation")
    
    def commit_current_files(self):
        """Commit current files and trigger pipeline"""
        print("\n🔄 Committing files and triggering GitHub Actions...")
        
        # Check for MQL5 files
        import glob
        mql5_files = glob.glob("**/*.mq5", recursive=True)
        
        if not mql5_files:
            print("❌ No .mq5 files found to commit")
            return
        
        print(f"Found {len(mql5_files)} MQL5 files:")
        for f in mql5_files:
            print(f"  - {f}")
        
        commit_msg = input("Enter commit message (or press Enter for default): ").strip()
        if not commit_msg:
            commit_msg = "AI-generated professional MQL5 trading system"
        
        if self.commit_and_trigger_pipeline(commit_msg):
            monitor = input("Monitor pipeline results? (y/n): ").strip().lower()
            if monitor == 'y':
                self.wait_for_pipeline_results()
    
    def file_save_helper(self):
        """Helper for saving files to correct locations"""
        print("\n📦 File Save Helper")
        print("Ensure your files are saved to:")
        print("  📊 Indicators: Mt5-Lab/Indicators/YourIndicator.mq5")
        print("  🤖 EAs: Mt5-Lab/Experts/YourEA.mq5")
        print("  📝 Scripts: Mt5-Lab/Scripts/YourScript.mq5")
        print("  🐍 Python: Mt5-Lab/Python/YourAnalysis.py")
        
        # List current files
        import glob
        print(f"\nCurrent files in {self.working_dir}:")
        
        for folder in ['Experts', 'Indicators', 'Scripts', 'Python']:
            files = glob.glob(f"{folder}/*.mq5") + glob.glob(f"{folder}/*.py")
            if files:
                print(f"  {folder}/")
                for f in files:
                    print(f"    - {f}")

def main():
    """Main entry point"""
    try:
        integration = Mt5LabChatGPTIntegration()
        integration.interactive_mode()
    except KeyboardInterrupt:
        print("\n\n👋 Happy trading with Mt5-Lab!")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
