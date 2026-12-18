# Local AI agent · Bruno Turri

[Português](#português) · [English](#english) · [Ollama tool calling](https://docs.ollama.com/capabilities/tool-calling)

## Português

Este agente usa Qwen3 via Ollama para consultar uma tarefa fictícia e resumir sua situação. O modelo propõe uma chamada de ferramenta. O Python aceita somente uma consulta de leitura ao identificador selecionado. Em seguida, envia a evidência ao modelo para uma resposta curta, sem acesso a ferramentas nessa segunda etapa.

Use Python 3.10+ e [Ollama](https://ollama.com/download). Abra o aplicativo Ollama ou rode `ollama serve` em outro terminal se o serviço ainda não estiver ativo. O primeiro download exige internet e espaço para o modelo. Execute nesta pasta, sem chave ou dependências Python externas.

```sh
ollama pull qwen3
python agent.py DEMO-02
python agent.py DEMO-01 --lang en
```

Compare `model_summary` com `evidence`, a fonte de referência. DEMO-02 aguarda revisão após duas tentativas e DEMO-01 foi concluída na primeira. A resposta do modelo pode variar e conter erros. Não há acesso a arquivos de clientes, comandos ou dados de produção. O programa consulta apenas o serviço local em 127.0.0.1 na porta 11434.

Os testes usam respostas simuladas e funcionam sem Ollama. Eles verificam a orquestração e os limites da ferramenta. Para avaliar a resposta do modelo, rode os dois exemplos acima com Ollama ativo.

```sh
python -m unittest -v
```

## English

A local Qwen3 model requests a synthetic job status through Ollama. Python validates the tool name, exact reference and argument set before reading a fixture. The second inference receives the evidence with tools disabled. The program rejects extra calls and never executes model-generated commands.

Use Python 3.10+ and [Ollama](https://ollama.com/download). Start the desktop app or run `ollama serve` in a separate terminal if needed. The initial model download requires internet and storage. Run these commands from this directory.

```sh
ollama pull qwen3
python agent.py DEMO-01 --lang en
python agent.py DEMO-02 --lang en
python -m unittest -v
```

No API key or pip packages required. The client connects directly to 127.0.0.1 on port 11434. DEMO-01 completed on the first attempt. DEMO-02 awaits review after two attempts. Compare the generated summary to the structured evidence because model output can be inaccurate. The offline tests use mock responses and exercise the control flow independently of model quality. Use the commands above for live validation.

License pending author decision.
