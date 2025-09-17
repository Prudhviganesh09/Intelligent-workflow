import React, { useMemo } from 'react';
import { ReactFlow, Controls, Background, MiniMap } from 'reactflow';
import 'reactflow/dist/style.css';

// Custom Node Components
const UserQueryNode = ({ data }) => (
  <div style={{
    padding: '10px',
    border: '2px solid #1976d2',
    borderRadius: '8px',
    background: '#e3f2fd',
    minWidth: '150px',
    textAlign: 'center',
  }}>
    <div style={{ fontWeight: 'bold', marginBottom: '5px' }}>🔍 User Query</div>
    <div style={{ fontSize: '12px' }}>{data.label}</div>
  </div>
);

const KnowledgeBaseNode = ({ data }) => (
  <div style={{
    padding: '10px',
    border: '2px solid #388e3c',
    borderRadius: '8px',
    background: '#e8f5e8',
    minWidth: '150px',
    textAlign: 'center',
  }}>
    <div style={{ fontWeight: 'bold', marginBottom: '5px' }}>📚 Knowledge Base</div>
    <div style={{ fontSize: '12px' }}>{data.label}</div>
  </div>
);

const LLMEngineNode = ({ data }) => (
  <div style={{
    padding: '10px',
    border: '2px solid #f57c00',
    borderRadius: '8px',
    background: '#fff3e0',
    minWidth: '150px',
    textAlign: 'center',
  }}>
    <div style={{ fontWeight: 'bold', marginBottom: '5px' }}>🤖 LLM Engine</div>
    <div style={{ fontSize: '12px' }}>{data.label}</div>
  </div>
);

const OutputNode = ({ data }) => (
  <div style={{
    padding: '10px',
    border: '2px solid #7b1fa2',
    borderRadius: '8px',
    background: '#f3e5f5',
    minWidth: '150px',
    textAlign: 'center',
  }}>
    <div style={{ fontWeight: 'bold', marginBottom: '5px' }}>💬 Output</div>
    <div style={{ fontSize: '12px' }}>{data.label}</div>
  </div>
);

// Define nodeTypes outside the component to prevent recreation on every render
const nodeTypes = {
  user_query: UserQueryNode,
  knowledge_base: KnowledgeBaseNode,
  llm_engine: LLMEngineNode,
  output: OutputNode,
};

const WorkflowBuilder = ({
  nodes,
  edges,
  onNodesChange,
  onEdgesChange,
  onNodeClick,
  onNodeDragStop,
  onConnect,
}) => {
  // Memoize the nodeTypes to prevent unnecessary re-renders
  const memoizedNodeTypes = useMemo(() => nodeTypes, []);

  return (
    <div style={{ width: '100%', height: '100%' }}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onNodeClick={onNodeClick}
        onNodeDragStop={onNodeDragStop}
        onConnect={onConnect}
        nodeTypes={memoizedNodeTypes}
        fitView
        attributionPosition="bottom-left"
      >
        <Controls />
        <Background />
        <MiniMap />
      </ReactFlow>
    </div>
  );
};

export default WorkflowBuilder;
