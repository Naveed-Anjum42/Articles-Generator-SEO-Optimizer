# AI Article Generator & SEO Optimizer

A comprehensive Streamlit application that leverages CrewAI, OpenAI's GPT-4, and Google's Gemini to automatically generate high-quality, SEO-optimized articles. The system integrates real-time web research, advanced AI agents, and comprehensive SEO analysis.

## 🚀 Features

- **Multi-AI Integration**: Combines OpenAI GPT-4 and Google Gemini for diverse AI perspectives
- **Intelligent Web Research**: Two scraping methods (BeautifulSoup & Serper API)
- **CrewAI Workflow**: Specialized AI agents for research, writing, SEO, and editing
- **Comprehensive SEO Analysis**: Keyword optimization, readability scores, and recommendations
- **Real-time Content Generation**: Up-to-date information and trending topics
- **Multi-format Export**: JSON and text export options
- **Social Media Integration**: Auto-generated social media content
- **Image Suggestions**: AI-powered visual content recommendations

## 📁 Project Structure

```
ai-article-generator/
├── main.py                 # Streamlit application entry point
├── config.py              # Configuration settings and constants
├── agents.py              # CrewAI agents definition
├── tasks.py               # CrewAI tasks definition
├── article_generator.py   # Main article generation logic
├── seo_optimizer.py       # SEO analysis and optimization
├── web_scraper_bs.py      # BeautifulSoup web scraper
├── web_scraper_serper.py  # Serper API web scraper
├── requirements.txt       # Project dependencies
└── README.md             # This file
```

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- OpenAI API key
- Google Gemini API key
- Serper API key (optional, for premium search)

### Step 1: Clone or Download Files

Create a new directory and save all the provided Python files:

```bash
mkdir ai-article-generator
cd ai-article-generator
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Additional Setup (if needed)

Install NLTK data (for text processing):

```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
```

## 🔑 API Keys Setup

### Required API Keys

1. **OpenAI API Key**
   - Visit [OpenAI Platform](https://platform.openai.com/)
   - Create an account and generate an API key
   - Ensure you have access to GPT-4

2. **Google Gemini API Key**
   - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a new API key for Gemini

3. **Serper API Key (Optional)**
   - Visit [Serper.dev](https://serper.dev/)
   - Sign up for an account and get your API key
   - Provides 2,500 free searches per month

### Environment Variables (Optional)

Create a `.env` file in your project directory:

```env
OPENAI_API_KEY=your_openai_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
SERPER_API_KEY=your_serper_api_key_here
```

## 🚀 Usage

### Running the Application

```bash
streamlit run main.py
```

The application will open in your default web browser at `http://localhost:8501`

### Using the Application

1. **Configure API Keys**
   - Enter your OpenAI and Gemini API keys in the sidebar
   - Choose your search method (BeautifulSoup or Serper API)
   - If using Serper API, enter your Serper API key

2. **Set Generation Parameters**
   - Adjust maximum words, SEO focus, and content options
   - Choose whether to include image suggestions and meta descriptions

3. **Enter Article Details**
   - **Topic**: Main subject of your article
   - **Keywords**: Target keywords (one per line)
   - **Tone**: Writing style (Professional, Conversational, Academic, Creative)
   - **Target Audience**: Who you're writing for
   - **Article Type**: Blog Post, News Article, How-to Guide, etc.

4. **Generate Article**
   - Click "🚀 Generate Article"
   - Wait for the AI agents to research, write, and optimize
   - View results in the tabbed interface

5. **Review and Export**
   - Check the generated article, SEO analysis, and research data
   - Export as JSON or text file
   - Use the social media content for promotion

## 📊 Features Explained

### Web Scraping Methods

**BeautifulSoup (Free)**

- Uses Google search results
- Free but limited by rate limiting
- Good for moderate usage

**Serper API (Paid)**

- Professional search API
- 2,500 free searches/month
- More reliable and faster
- Better for production use

### CrewAI Agents

1. **Research Analyst**: Gathers comprehensive topic data
2. **Content Writer**: Creates engaging article content
3. **SEO Specialist**: Optimizes for search engines
4. **Editor**: Reviews and refines content quality
5. **Meta Content Specialist**: Creates titles and descriptions
6. **Visual Content Strategist**: Suggests images and visuals
7. **Fact Checker**: Verifies information accuracy

### SEO Features

- Keyword density analysis
- Readability scoring (Flesch Reading Ease)
- Meta description optimization
- Title optimization
- Content structure analysis
- Actionable SEO recommendations

## 🔧 Configuration Options

### Article Settings

- **Max Words**: 500-3000 words
- **SEO Focus**: High/Medium/Low optimization
- **Tone**: Professional, Conversational, Academic, Creative
- **Article Types**: Blog Post, News Article, How-to Guide, Listicle, Review

### Advanced Configuration

Edit `config.py` to customize:

- SEO parameters and thresholds
- Prompt templates for AI agents
- Web scraping settings
- Error messages and responses

## 🚨 Troubleshooting

### Common Issues

1. **API Key Errors**
   - Verify your API keys are correct
   - Check API usage limits and billing
   - Ensure keys have proper permissions

2. **Web Scraping Issues**
   - Switch between BeautifulSoup and Serper API
   - Check internet connection
   - Verify no firewall blocking

3. **CrewAI Errors**
   - Update to latest CrewAI version
   - Check agent configuration
   - Verify LangChain compatibility

4. **Memory Issues**
   - Reduce max_words setting
   - Limit number of research sources
   - Close other applications

### Performance Optimization

- Use Serper API for better research quality
- Reduce word count for faster generation
- Limit keywords to 3-5 for better focus
- Use SSD storage for better performance

## 📈 Best Practices

### Content Quality

1. **Topic Selection**
   - Choose specific, focused topics
   - Avoid overly broad subjects
   - Research trending keywords

2. **Keyword Strategy**
   - Use 3-5 relevant keywords
   - Include long-tail keywords
   - Balance competition and search volume

3. **Content Optimization**
   - Aim for 1000+ words for better SEO
   - Use clear headings and structure
   - Include actionable insights

### SEO Optimization

1. **Keyword Placement**
   - Include primary keyword in title
   - Use keywords in headings naturally
   - Maintain 1-3% keyword density

2. **Content Structure**
   - Use H2 and H3 headings
   - Keep paragraphs under 150 words
   - Include bullet points and lists

3. **Meta Content**
   - Write compelling meta descriptions
   - Keep titles under 60 characters
   - Include call-to-action phrases

## 🔄 Updates and Maintenance

### Regular Updates

- Update dependencies monthly
- Check for new CrewAI features
- Monitor API usage and costs
- Update prompts based on results

### Monitoring Performance

- Track generation success rates
- Monitor SEO scores over time
- Analyze which configurations work best
- Keep logs of any errors

## 📝 License and Usage

This is a proof-of-concept application. Please ensure you:

- Comply with all API terms of service
- Respect website robots.txt files
- Use generated content responsibly
- Review and fact-check all output
- Follow copyright and plagiarism guidelines

## 🆘 Support

For issues and questions:

1. Check the troubleshooting section
2. Review API documentation
3. Check CrewAI and LangChain docs
4. Verify all dependencies are installed
5. Test with simple topics first

## 🔮 Future Enhancements

Potential improvements:

- Integration with WordPress/CMS
- Automated publishing workflows
- Performance analytics dashboard
- Multi-language support
- Custom AI model fine-tuning
- Automated image generation
- Plagiarism detection
- Content calendar integration

---

**Note**: This application generates AI content that should be reviewed and edited before publication. Always verify facts and ensure content meets your quality standards.
